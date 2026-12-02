package com.hrflow.attendance;

import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.hrflow.common.audit.AuditService;
import com.hrflow.common.exception.BusinessException;
import com.hrflow.common.util.Sql;
import com.hrflow.common.util.Vn;
import com.hrflow.security.AuthUser;
import com.hrflow.security.Principals;

/**
 * Hậu kiểm ảnh minh chứng chấm công (SRS FR-07): HR lấy mẫu ngẫu nhiên theo tỷ lệ % trong một khoảng ngày,
 * xem ảnh từng lượt (mỗi lượt xem đã có nhật ký VIEW_ATTENDANCE_PHOTO) rồi ghi kết quả Đạt / Nghi vấn.
 * Mỗi lượt kiểm giữ lại người kiểm, thời điểm và ghi chú; kết quả tổng hợp lấy từ báo cáo hậu kiểm.
 * Chỉ HR; không lấy mẫu lượt chấm của chính người tạo đợt (độc lập khi kiểm).
 */
@Service
public class PhotoReviewService {

    private static final Set<String> RESULTS = Set.of("PASSED", "SUSPICIOUS");
    private static final int MAX_RANGE_DAYS = 93;

    // Tập có thể lấy mẫu: lượt chấm QR còn ít nhất một ảnh chưa bị xóa, chưa nằm trong đợt hậu kiểm nào.
    private static final String POPULATION = """
            FROM attendance_record a
            WHERE a.work_date BETWEEN ? AND ? AND a.method = 'QR' AND a.employee_id <> ?
              AND EXISTS (SELECT 1 FROM attendance_photo p
                          WHERE p.id IN (a.check_in_photo_id, a.check_out_photo_id) AND p.purged_at IS NULL)
              AND NOT EXISTS (SELECT 1 FROM photo_review_item i WHERE i.attendance_id = a.id)
            """;

    private static final String BATCH_SELECT = """
            SELECT b.id, b.from_date, b.to_date, b.sample_percent, b.population_size, b.sample_size, b.note,
                   b.created_at, b.completed_at, COALESCE(ce.full_name, ca.email) AS created_by_name,
                   COUNT(i.id) FILTER (WHERE i.result = 'PENDING') AS pending_count,
                   COUNT(i.id) FILTER (WHERE i.result = 'PASSED') AS passed_count,
                   COUNT(i.id) FILTER (WHERE i.result = 'SUSPICIOUS') AS suspicious_count,
                   COUNT(i.id) FILTER (WHERE i.result = 'SUSPICIOUS' AND i.resolved_at IS NULL) AS open_suspicious_count
            FROM photo_review_batch b JOIN user_account ca ON ca.id = b.created_by
            LEFT JOIN employee ce ON ce.id = ca.employee_id LEFT JOIN photo_review_item i ON i.batch_id = b.id
            """;
    private static final String BATCH_GROUP = " GROUP BY b.id, ce.full_name, ca.email ";

    private static final String ITEM_SELECT = """
            SELECT i.id, i.batch_id, i.attendance_id, a.work_date, a.employee_id, e.code AS employee_code,
                   e.full_name AS employee_name, a.check_in_at, a.check_out_at,
                   pi.name AS check_in_point, po.name AS check_out_point,
                   (phi.id IS NOT NULL AND phi.purged_at IS NULL) AS has_check_in_photo,
                   (pho.id IS NOT NULL AND pho.purged_at IS NULL) AS has_check_out_photo,
                   i.result, i.note, i.reviewed_at, COALESCE(re.full_name, ra.email) AS reviewed_by_name,
                   i.resolved_at, i.resolution_note, COALESCE(se.full_name, sa.email) AS resolved_by_name
            FROM photo_review_item i JOIN attendance_record a ON a.id = i.attendance_id
            JOIN employee e ON e.id = a.employee_id
            LEFT JOIN attendance_point pi ON pi.id = a.check_in_point_id LEFT JOIN attendance_point po ON po.id = a.check_out_point_id
            LEFT JOIN attendance_photo phi ON phi.id = a.check_in_photo_id LEFT JOIN attendance_photo pho ON pho.id = a.check_out_photo_id
            LEFT JOIN user_account ra ON ra.id = i.reviewed_by LEFT JOIN employee re ON re.id = ra.employee_id
            LEFT JOIN user_account sa ON sa.id = i.resolved_by LEFT JOIN employee se ON se.id = sa.employee_id
            """;

    private final JdbcTemplate jdbc;
    private final AuditService audit;

    public PhotoReviewService(JdbcTemplate jdbc, AuditService audit) {
        this.jdbc = jdbc;
        this.audit = audit;
    }

    public List<Map<String, Object>> list() {
        Principals.requireRole("HR");
        return Sql.camel(jdbc.queryForList(BATCH_SELECT + BATCH_GROUP + " ORDER BY b.id DESC LIMIT 200"));
    }

    public Map<String, Object> detail(long id) {
        Principals.requireRole("HR");
        Map<String, Object> out = new LinkedHashMap<>(
                Sql.one(jdbc, "Không tìm thấy đợt hậu kiểm", BATCH_SELECT + " WHERE b.id = ? " + BATCH_GROUP, id));
        out.put("items", Sql.camel(jdbc.queryForList(ITEM_SELECT + " WHERE i.batch_id = ? ORDER BY e.code, a.work_date", id)));
        return out;
    }

    @Transactional
    public Map<String, Object> create(LocalDate from, LocalDate to, double percent, String note) {
        AuthUser hr = Principals.requireRole("HR");
        if (to.isBefore(from)) {
            throw BusinessException.unprocessable("VALIDATION_ERROR", "Ngày kết thúc phải từ ngày bắt đầu trở đi");
        }
        if (ChronoUnit.DAYS.between(from, to) > MAX_RANGE_DAYS) {
            throw BusinessException.unprocessable("VALIDATION_ERROR", "Khoảng ngày lấy mẫu tối đa " + MAX_RANGE_DAYS + " ngày");
        }
        if (to.isAfter(Vn.today())) {
            throw BusinessException.unprocessable("VALIDATION_ERROR", "Không lấy mẫu cho ngày chưa diễn ra");
        }
        if (!(percent > 0 && percent <= 100)) {
            throw BusinessException.unprocessable("VALIDATION_ERROR", "Tỷ lệ lấy mẫu phải lớn hơn 0 và không quá 100%");
        }
        long own = hr.employeeId() == null ? -1L : hr.employeeId();
        Integer population = jdbc.queryForObject("SELECT COUNT(*) " + POPULATION, Integer.class, from, to, own);
        if (population == null || population == 0) {
            throw BusinessException.unprocessable("NO_PHOTO_TO_REVIEW",
                    "Không có lượt chấm nào còn ảnh (chưa quá thời hạn lưu) và chưa được hậu kiểm trong khoảng ngày này");
        }
        int sample = (int) Math.min(population, Math.max(1, Math.ceil(population * percent / 100.0)));
        Long id = jdbc.queryForObject("""
                INSERT INTO photo_review_batch(from_date, to_date, sample_percent, population_size, sample_size, note, created_by)
                VALUES (?, ?, ?, ?, ?, ?, ?) RETURNING id
                """, Long.class, from, to, percent, population, sample, blankToNull(note), hr.userId());
        jdbc.update("INSERT INTO photo_review_item(batch_id, attendance_id) SELECT ?, a.id " + POPULATION
                + " ORDER BY random() LIMIT ?", id, from, to, own, sample);
        audit.success("PHOTO_REVIEW_CREATE", "photo_review_batch", id, note, null,
                Map.of("from", from.toString(), "to", to.toString(), "percent", percent, "population", population, "sample", sample));
        return detail(id);
    }

    @Transactional
    public Map<String, Object> decide(long batchId, long itemId, String result, String note) {
        AuthUser hr = Principals.requireRole("HR");
        if (result == null || !RESULTS.contains(result)) {
            throw BusinessException.unprocessable("VALIDATION_ERROR", "Kết quả phải là PASSED hoặc SUSPICIOUS");
        }
        String n = blankToNull(note);
        if ("SUSPICIOUS".equals(result) && n == null) {
            throw BusinessException.unprocessable("NOTE_REQUIRED", "Ghi chú là bắt buộc khi đánh dấu nghi vấn");
        }
        Map<String, Object> item = lockItem(batchId, itemId);
        long employeeId = ((Number) item.get("employee_id")).longValue();
        if (hr.employeeId() != null && hr.employeeId() == employeeId) {
            throw BusinessException.forbidden("SELF_REVIEW", "Không tự hậu kiểm lượt chấm công của chính mình");
        }
        if (!"PENDING".equals(item.get("result"))) {
            throw BusinessException.conflict("INVALID_STATE", "Lượt này đã được ghi nhận kết quả hậu kiểm");
        }
        jdbc.update("UPDATE photo_review_item SET result = ?, note = ?, reviewed_by = ?, reviewed_at = now() WHERE id = ?",
                result, n, hr.userId(), itemId);
        Integer pending = jdbc.queryForObject("SELECT COUNT(*) FROM photo_review_item WHERE batch_id = ? AND result = 'PENDING'",
                Integer.class, batchId);
        if (pending != null && pending == 0) {
            jdbc.update("UPDATE photo_review_batch SET completed_at = now() WHERE id = ? AND completed_at IS NULL", batchId);
        }
        audit.success("PHOTO_REVIEW_DECISION", "photo_review_item", itemId, n, null,
                Map.of("batchId", batchId, "attendanceId", item.get("attendance_id"), "result", result));
        return detail(batchId);
    }

    /** Đóng một nghi vấn đã xác minh xong (ghi kết luận); sau đó ảnh mới được xóa theo thời hạn lưu. */
    @Transactional
    public Map<String, Object> resolve(long batchId, long itemId, String note) {
        AuthUser hr = Principals.requireRole("HR");
        String n = blankToNull(note);
        if (n == null) {
            throw BusinessException.unprocessable("NOTE_REQUIRED", "Phải ghi kết luận xử lý nghi vấn");
        }
        Map<String, Object> item = lockItem(batchId, itemId);
        if (!"SUSPICIOUS".equals(item.get("result"))) {
            throw BusinessException.conflict("INVALID_STATE", "Chỉ đóng được lượt đã đánh dấu nghi vấn");
        }
        if (item.get("resolved_at") != null) {
            throw BusinessException.conflict("INVALID_STATE", "Nghi vấn này đã được đóng");
        }
        jdbc.update("UPDATE photo_review_item SET resolved_by = ?, resolved_at = now(), resolution_note = ? WHERE id = ?",
                hr.userId(), n, itemId);
        audit.success("PHOTO_REVIEW_RESOLVE", "photo_review_item", itemId, n, null, Map.of("batchId", batchId));
        return detail(batchId);
    }

    /** Báo cáo hậu kiểm theo ngày tạo đợt; mặc định 90 ngày gần nhất. */
    public Map<String, Object> report(LocalDate from, LocalDate to) {
        Principals.requireRole("HR");
        LocalDate end = to == null ? Vn.today() : to;
        LocalDate start = from == null ? end.minusDays(89) : from;
        if (end.isBefore(start)) {
            throw BusinessException.unprocessable("VALIDATION_ERROR", "Ngày kết thúc phải từ ngày bắt đầu trở đi");
        }
        String inRange = " (b.created_at AT TIME ZONE 'Asia/Ho_Chi_Minh')::date BETWEEN ? AND ? ";
        Map<String, Object> totals = jdbc.queryForMap("""
                SELECT COUNT(DISTINCT b.id) AS batch_count, COUNT(i.id) AS sampled,
                       COUNT(i.id) FILTER (WHERE i.result <> 'PENDING') AS reviewed,
                       COUNT(i.id) FILTER (WHERE i.result = 'PENDING') AS pending,
                       COUNT(i.id) FILTER (WHERE i.result = 'PASSED') AS passed,
                       COUNT(i.id) FILTER (WHERE i.result = 'SUSPICIOUS') AS suspicious,
                       COUNT(i.id) FILTER (WHERE i.result = 'SUSPICIOUS' AND i.resolved_at IS NULL) AS open_suspicious
                FROM photo_review_batch b LEFT JOIN photo_review_item i ON i.batch_id = b.id WHERE""" + inRange, start, end);
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("from", start);
        out.put("to", end);
        out.putAll(Sql.camel(totals));
        long reviewed = ((Number) totals.get("reviewed")).longValue();
        long suspicious = ((Number) totals.get("suspicious")).longValue();
        out.put("suspiciousRate", reviewed == 0 ? 0.0 : Math.round(suspicious * 1000.0 / reviewed) / 10.0);
        out.put("byReviewer", Sql.camel(jdbc.queryForList("""
                SELECT COALESCE(e.full_name, a.email) AS reviewer_name,
                       COUNT(*) AS reviewed,
                       COUNT(*) FILTER (WHERE i.result = 'PASSED') AS passed,
                       COUNT(*) FILTER (WHERE i.result = 'SUSPICIOUS') AS suspicious
                FROM photo_review_item i JOIN photo_review_batch b ON b.id = i.batch_id
                JOIN user_account a ON a.id = i.reviewed_by LEFT JOIN employee e ON e.id = a.employee_id
                WHERE i.result <> 'PENDING' AND""" + inRange + " GROUP BY e.full_name, a.email ORDER BY reviewed DESC", start, end)));
        out.put("batches", Sql.camel(jdbc.queryForList(
                BATCH_SELECT + " WHERE" + inRange + BATCH_GROUP + " ORDER BY b.id DESC", start, end)));
        out.put("suspiciousItems", Sql.camel(jdbc.queryForList(ITEM_SELECT
                + " JOIN photo_review_batch b ON b.id = i.batch_id WHERE i.result = 'SUSPICIOUS' AND" + inRange
                + " ORDER BY i.reviewed_at DESC LIMIT 200", start, end)));
        return out;
    }

    private Map<String, Object> lockItem(long batchId, long itemId) {
        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT i.id, i.result, i.resolved_at, i.attendance_id, a.employee_id
                FROM photo_review_item i JOIN attendance_record a ON a.id = i.attendance_id
                WHERE i.id = ? AND i.batch_id = ? FOR UPDATE OF i
                """, itemId, batchId);
        if (rows.isEmpty()) {
            throw new com.hrflow.common.exception.ResourceNotFoundException("Không tìm thấy lượt hậu kiểm");
        }
        return rows.get(0);
    }

    private static String blankToNull(String s) {
        return s == null || s.isBlank() ? null : s.trim();
    }
}
