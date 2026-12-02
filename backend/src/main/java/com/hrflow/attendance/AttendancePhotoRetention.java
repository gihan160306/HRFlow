package com.hrflow.attendance;

import java.sql.Timestamp;
import java.time.Instant;
import java.util.Map;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.context.event.ApplicationReadyEvent;
import org.springframework.context.event.EventListener;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import com.hrflow.common.util.Vn;

/**
 * Thời hạn lưu ảnh minh chứng chấm công (SRS FR-07): mặc định 3 tháng, quá hạn thì xóa nội dung ảnh
 * (content = NULL, purged_at) nhưng giữ bản ghi công và dòng ảnh để biết lượt đó từng có ảnh.
 * Chạy hằng đêm lúc 00:20 giờ Việt Nam và một lần khi khởi động; kết quả ghi vào job_run_log.
 * <p>Không xóa ảnh còn cần cho nghiệp vụ: bản ghi công đang {@code NEEDS_REVIEW}, hoặc lượt đang nằm trong
 * đợt hậu kiểm ở trạng thái chờ kiểm / nghi vấn chưa xử lý.
 * Đặt {@code ATTENDANCE_PHOTO_RETENTION_MONTHS=0} để tắt việc xóa tự động.
 */
@Component
public class AttendancePhotoRetention {

    private static final Logger log = LoggerFactory.getLogger(AttendancePhotoRetention.class);

    private final JdbcTemplate jdbc;
    private final int retentionMonths;

    public AttendancePhotoRetention(JdbcTemplate jdbc,
                                    @Value("${hrflow.attendance.photo-retention-months:3}") int retentionMonths) {
        this.jdbc = jdbc;
        this.retentionMonths = retentionMonths;
    }

    @EventListener(ApplicationReadyEvent.class)
    public void onStartup() {
        runSafely("startup");
    }

    @Scheduled(cron = "0 20 0 * * *", zone = "Asia/Ho_Chi_Minh")
    public void nightly() {
        runSafely("nightly");
    }

    private void runSafely(String trigger) {
        Instant started = Instant.now();
        String result = "SUCCESS";
        String message;
        try {
            message = purgeExpired();
        } catch (RuntimeException ex) {
            log.error("Job xóa ảnh minh chứng quá hạn lỗi", ex);
            result = "FAILED";
            message = ex.getClass().getSimpleName() + ": " + ex.getMessage();
        }
        jdbc.update("INSERT INTO job_run_log(job_name, run_key, started_at, finished_at, result, message) VALUES (?, ?, ?, ?, ?, ?)",
                "PHOTO_RETENTION", trigger + ":" + Vn.today(), Timestamp.from(started), Timestamp.from(Instant.now()), result,
                message.length() > 1900 ? message.substring(0, 1900) : message);
    }

    /** Xóa nội dung ảnh quá hạn trong một câu lệnh (nguyên tử). Trả về mô tả kết quả. */
    public String purgeExpired() {
        if (retentionMonths <= 0) {
            return "Tắt xóa tự động (thời hạn lưu = 0)";
        }
        Map<String, Object> r = jdbc.queryForMap("""
                WITH d AS (
                    UPDATE attendance_photo p SET content = NULL, purged_at = now()
                    WHERE p.purged_at IS NULL AND p.created_at < now() - make_interval(months => ?)
                      AND NOT EXISTS (
                          SELECT 1 FROM attendance_record a
                          WHERE (a.check_in_photo_id = p.id OR a.check_out_photo_id = p.id) AND a.status = 'NEEDS_REVIEW')
                      AND NOT EXISTS (
                          SELECT 1 FROM photo_review_item i JOIN attendance_record a ON a.id = i.attendance_id
                          WHERE (a.check_in_photo_id = p.id OR a.check_out_photo_id = p.id)
                            AND (i.result = 'PENDING' OR (i.result = 'SUSPICIOUS' AND i.resolved_at IS NULL)))
                    RETURNING p.size_bytes)
                SELECT count(*) AS n, COALESCE(sum(size_bytes), 0) AS bytes FROM d
                """, retentionMonths);
        long n = ((Number) r.get("n")).longValue();
        long bytes = ((Number) r.get("bytes")).longValue();
        String size = bytes < 1024 ? bytes + " B" : (bytes / 1024) + " KB";
        return "Thời hạn lưu " + retentionMonths + " tháng; đã xóa " + n + " ảnh (" + size + ")";
    }
}
