package com.hrflow.common.mail;

import java.util.List;
import java.util.Map;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.mail.javamail.JavaMailSender;
import org.springframework.mail.javamail.MimeMessageHelper;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;

import jakarta.mail.internet.MimeMessage;

/**
 * Dịch vụ email (outbox): thông báo quan trọng (đơn nghỉ/OT được duyệt hoặc từ chối, phiếu lương mới, cảnh báo hợp đồng…)
 * được ghi vào bảng email_log trong cùng giao dịch, job nền gửi qua SMTP và thử lại tối đa 3 lần.
 * Khi phát triển/demo dùng Mailpit (hộp thư giả, xem tại http://localhost:8025); khi triển khai thật chỉ cần đổi MAIL_HOST/MAIL_PORT.
 * Người dùng tắt nhận email trong tùy chọn thông báo thì không gửi (mặc định bật).
 */
@Service
public class EmailService {

    private static final Logger log = LoggerFactory.getLogger(EmailService.class);
    static final int MAX_ATTEMPTS = 3;

    private final JdbcTemplate jdbc;
    private final JavaMailSender sender;
    private final boolean enabled;
    private final String from;
    private final String appUrl;

    public EmailService(JdbcTemplate jdbc, JavaMailSender sender,
                        @Value("${hrflow.mail.enabled:true}") boolean enabled,
                        @Value("${hrflow.mail.from:no-reply@hnqmedia.example}") String from,
                        @Value("${hrflow.mail.app-url:http://localhost:3000}") String appUrl) {
        this.jdbc = jdbc;
        this.sender = sender;
        this.enabled = enabled;
        this.from = from;
        this.appUrl = appUrl.replaceAll("/+$", "");
    }

    /** Đưa email vào hàng đợi cho một tài khoản (bỏ qua KIOSK, tài khoản không hoạt động, người đã tắt nhận email). */
    public void enqueue(long accountId, String title, String message, String link) {
        if (!enabled) {
            return;
        }
        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT a.email, COALESCE(p.email_enabled, TRUE) AS email_enabled, COALESCE(e.full_name, a.email) AS name
                FROM user_account a LEFT JOIN notification_preference p ON p.account_id = a.id
                LEFT JOIN employee e ON e.id = a.employee_id
                WHERE a.id = ? AND a.status = 'ACTIVE' AND a.role <> 'KIOSK'
                """, accountId);
        if (rows.isEmpty() || !Boolean.TRUE.equals(rows.get(0).get("email_enabled"))) {
            return;
        }
        Map<String, Object> r = rows.get(0);
        jdbc.update("INSERT INTO email_log(account_id, recipient, subject, body) VALUES (?, ?, ?, ?)",
                accountId, r.get("email"), ("[HRFlow] " + title).substring(0, Math.min(300, ("[HRFlow] " + title).length())),
                render(String.valueOf(r.get("name")), title, message, link));
    }

    String render(String name, String title, String message, String link) {
        String url = link == null || link.isBlank() ? appUrl : appUrl + (link.startsWith("/") ? link : "/" + link);
        return "<div style=\"font-family:Arial,sans-serif;font-size:14px;color:#1e293b\">"
                + "<p>Xin chào <b>" + esc(name) + "</b>,</p>"
                + "<p><b>" + esc(title) + "</b></p><p>" + esc(message) + "</p>"
                + "<p><a href=\"" + esc(url) + "\" style=\"background:#2563eb;color:#fff;padding:8px 14px;border-radius:6px;text-decoration:none\">Mở HRFlow</a></p>"
                + "<p style=\"color:#64748b;font-size:12px\">Email tự động từ HRFlow – HNQ Media. Bạn có thể tắt nhận email trong mục Thông báo.</p></div>";
    }

    private static String esc(String s) {
        return s == null ? "" : s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\"", "&quot;");
    }

    /** Gửi các email đang chờ (và thử lại email lỗi chưa quá số lần cho phép). */
    @Scheduled(fixedDelay = 10000, initialDelay = 20000)
    public void flush() {
        if (!enabled) {
            return;
        }
        List<Map<String, Object>> pending = jdbc.queryForList("""
                SELECT id, recipient, subject, body FROM email_log
                WHERE status = 'PENDING' OR (status = 'FAILED' AND attempts < ?) ORDER BY id LIMIT 50
                """, MAX_ATTEMPTS);
        for (Map<String, Object> m : pending) {
            long id = ((Number) m.get("id")).longValue();
            try {
                MimeMessage mime = sender.createMimeMessage();
                MimeMessageHelper h = new MimeMessageHelper(mime, "UTF-8");
                h.setFrom(from);
                h.setTo((String) m.get("recipient"));
                h.setSubject((String) m.get("subject"));
                h.setText((String) m.get("body"), true);
                sender.send(mime);
                jdbc.update("UPDATE email_log SET status = 'SENT', attempts = attempts + 1, sent_at = now(), last_error = NULL WHERE id = ?", id);
            } catch (Exception ex) {
                String err = String.valueOf(ex.getMessage());
                log.warn("Gửi email #{} lỗi: {}", id, err);
                jdbc.update("UPDATE email_log SET status = 'FAILED', attempts = attempts + 1, last_error = ? WHERE id = ?",
                        err.substring(0, Math.min(900, err.length())), id);
            }
        }
    }
}
