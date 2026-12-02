package com.hrflow.auth;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.hrflow.common.audit.AuditService;
import com.hrflow.common.audit.NotificationService;
import com.hrflow.common.exception.BusinessException;
import com.hrflow.common.exception.ResourceNotFoundException;
import com.hrflow.common.util.Sql;
import com.hrflow.security.AuthUser;
import com.hrflow.security.Principals;

/**
 * Quên mật khẩu: nhân viên gặp HR, HR xác minh danh tính và tạo đề nghị; Admin thực hiện đặt lại.
 * Hệ thống sinh mật khẩu tạm (chỉ hiển thị cho Admin một lần), buộc đổi ngay, thu hồi phiên cũ và ghi nhật ký.
 * Người xác minh (HR) và người thực thi (Admin) là hai vai trò khác nhau (tách trách nhiệm).
 */
@Service
public class PasswordResetRequestService {

    private static final Set<String> METHODS = Set.of("IN_PERSON", "PHONE_CALLBACK", "MANAGER_CONFIRMED");

    private static final String SELECT = """
            SELECT r.id, r.account_id, a.email AS account_email, r.employee_id, e.code AS employee_code,
                   e.full_name AS employee_name, r.verification_method, r.note, r.status,
                   COALESCE(re.full_name, ra.email) AS requested_by_name, r.created_at,
                   COALESCE(pe.full_name, pa.email) AS processed_by_name, r.processed_at, r.process_note
            FROM password_reset_request r JOIN user_account a ON a.id = r.account_id
            JOIN employee e ON e.id = r.employee_id
            JOIN user_account ra ON ra.id = r.requested_by LEFT JOIN employee re ON re.id = ra.employee_id
            LEFT JOIN user_account pa ON pa.id = r.processed_by LEFT JOIN employee pe ON pe.id = pa.employee_id
            """;

    private final JdbcTemplate jdbc;
    private final AuthService auth;
    private final AuditService audit;
    private final NotificationService notifications;

    public PasswordResetRequestService(JdbcTemplate jdbc, AuthService auth, AuditService audit,
                                       NotificationService notifications) {
        this.jdbc = jdbc;
        this.auth = auth;
        this.audit = audit;
        this.notifications = notifications;
    }

    public List<Map<String, Object>> list() {
        Principals.requireRole("ADMIN", "HR");
        return Sql.camel(jdbc.queryForList(SELECT + " ORDER BY r.id DESC LIMIT 500"));
    }

    @Transactional
    public Map<String, Object> create(long employeeId, String method, String note) {
        AuthUser hr = Principals.requireRole("HR");
        if (method == null || !METHODS.contains(method)) {
            throw BusinessException.unprocessable("VALIDATION_ERROR", "Hình thức xác minh danh tính không hợp lệ");
        }
        if (note == null || note.isBlank()) {
            throw BusinessException.unprocessable("VALIDATION_ERROR", "Phải ghi rõ cách đã xác minh danh tính");
        }
        List<Map<String, Object>> acc = jdbc.queryForList("""
                SELECT a.id, a.status, e.status AS emp_status FROM user_account a JOIN employee e ON e.id = a.employee_id
                WHERE a.employee_id = ?
                """, employeeId);
        if (acc.isEmpty()) {
            throw BusinessException.unprocessable("ACCOUNT_NOT_FOUND", "Nhân viên chưa có tài khoản đăng nhập");
        }
        long accountId = ((Number) acc.get(0).get("id")).longValue();
        if (accountId == hr.userId()) {
            throw BusinessException.forbidden("SELF_RESET_REQUEST", "HR không tự đề nghị đặt lại mật khẩu cho chính mình");
        }
        if ("DISABLED".equals(acc.get(0).get("status")) || "TERMINATED".equals(acc.get(0).get("emp_status"))) {
            throw BusinessException.conflict("INVALID_STATE", "Tài khoản đã vô hiệu hoặc nhân viên đã nghỉ việc");
        }
        Integer open = jdbc.queryForObject("SELECT COUNT(*) FROM password_reset_request WHERE account_id = ? AND status = 'PENDING'",
                Integer.class, accountId);
        if (open != null && open > 0) {
            throw BusinessException.conflict("DUPLICATE_RESOURCE", "Tài khoản này đã có đề nghị đặt lại mật khẩu đang chờ Admin xử lý");
        }
        Long id = jdbc.queryForObject("""
                INSERT INTO password_reset_request(account_id, employee_id, verification_method, note, requested_by)
                VALUES (?, ?, ?, ?, ?) RETURNING id
                """, Long.class, accountId, employeeId, method, note.trim(), hr.userId());
        audit.success("CREATE_PASSWORD_RESET_REQUEST", "password_reset_request", id, note.trim(), null,
                Map.of("employeeId", employeeId, "method", method));
        notifications.toRole("ADMIN", "PASSWORD_RESET_REQUEST", "Đề nghị đặt lại mật khẩu",
                "HR đề nghị đặt lại mật khẩu cho một nhân viên (đã xác minh danh tính).", "/accounts", "pwreset-request:" + id);
        return Sql.camel(jdbc.queryForMap(SELECT + " WHERE r.id = ?", id));
    }

    @Transactional
    public Map<String, Object> process(long id, String note) {
        AuthUser admin = Principals.requireRole("ADMIN");
        Map<String, Object> r = lockPending(id);
        long accountId = ((Number) r.get("account_id")).longValue();
        Integer ok = jdbc.queryForObject("SELECT COUNT(*) FROM user_account WHERE id = ? AND status <> 'DISABLED'", Integer.class, accountId);
        if (ok == null || ok == 0) {
            throw BusinessException.conflict("INVALID_STATE", "Tài khoản đã bị vô hiệu hóa");
        }
        String password = AccountService.generatePassword();
        auth.setPassword(accountId, password, true); // buộc đổi MK, tăng token_version -> thu hồi mọi phiên cũ
        jdbc.update("""
                UPDATE password_reset_request SET status = 'DONE', processed_by = ?, processed_at = now(), process_note = ?
                WHERE id = ?
                """, admin.userId(), blankToNull(note), id);
        audit.success("RESET_PASSWORD", "user_account", accountId, "Theo đề nghị đặt lại #" + id, null, Map.of("requestId", id));
        notifications.toAccount(((Number) r.get("requested_by")).longValue(), "PASSWORD_RESET_DONE", "Đã đặt lại mật khẩu",
                "Admin đã đặt lại mật khẩu theo đề nghị #" + id + ". Liên hệ Admin để nhận mật khẩu tạm và chuyển cho nhân viên.",
                "/accounts", "pwreset-done:" + id);
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("request", Sql.camel(jdbc.queryForMap(SELECT + " WHERE r.id = ?", id)));
        out.put("temporaryPassword", password);
        return out;
    }

    @Transactional
    public Map<String, Object> reject(long id, String reason) {
        AuthUser admin = Principals.requireRole("ADMIN");
        Map<String, Object> r = lockPending(id);
        jdbc.update("""
                UPDATE password_reset_request SET status = 'REJECTED', processed_by = ?, processed_at = now(), process_note = ?
                WHERE id = ?
                """, admin.userId(), reason, id);
        audit.success("REJECT_PASSWORD_RESET_REQUEST", "password_reset_request", id, reason, null, null);
        notifications.toAccount(((Number) r.get("requested_by")).longValue(), "PASSWORD_RESET_REJECTED", "Đề nghị đặt lại mật khẩu bị từ chối",
                "Đề nghị #" + id + " bị từ chối: " + reason, "/accounts", "pwreset-rejected:" + id);
        return Sql.camel(jdbc.queryForMap(SELECT + " WHERE r.id = ?", id));
    }

    private Map<String, Object> lockPending(long id) {
        List<Map<String, Object>> rows = jdbc.queryForList(
                "SELECT account_id, requested_by, status FROM password_reset_request WHERE id = ? FOR UPDATE", id);
        if (rows.isEmpty()) {
            throw new ResourceNotFoundException("Không tìm thấy đề nghị đặt lại mật khẩu");
        }
        if (!"PENDING".equals(rows.get(0).get("status"))) {
            throw BusinessException.conflict("INVALID_STATE", "Đề nghị đã được xử lý");
        }
        return rows.get(0);
    }

    private static String blankToNull(String s) {
        return s == null || s.isBlank() ? null : s.trim();
    }
}
