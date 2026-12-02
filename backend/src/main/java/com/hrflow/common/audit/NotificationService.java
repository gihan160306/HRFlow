package com.hrflow.common.audit;

import java.util.List;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;

/** Thông báo trong ứng dụng; dedupe_key chống tạo trùng. */
@Service
public class NotificationService {

    private final JdbcTemplate jdbc;
    private final com.hrflow.common.mail.EmailService emails;

    public NotificationService(JdbcTemplate jdbc, com.hrflow.common.mail.EmailService emails) {
        this.jdbc = jdbc;
        this.emails = emails;
    }

    public void toAccount(Long accountId, String type, String title, String message, String link, String dedupeKey) {
        if (accountId == null) {
            return;
        }
        int inserted = jdbc.update("""
                INSERT INTO notification(recipient_account_id, notification_type, title, message, link, dedupe_key)
                VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT (dedupe_key) DO NOTHING
                """, accountId, type, title, message, link, dedupeKey);
        if (inserted > 0) {
            // Thông báo mới (không trùng) -> đồng thời đưa email vào hàng đợi (nếu người dùng bật nhận email)
            emails.enqueue(accountId, title, message, link);
        }
    }

    /** Gửi cho mọi tài khoản đang hoạt động của một role (vd. HR). */
    public void toRole(String role, String type, String title, String message, String link, String dedupeKey) {
        List<Long> ids = jdbc.queryForList("SELECT id FROM user_account WHERE role = ? AND status = 'ACTIVE'", Long.class, role);
        for (Long id : ids) {
            toAccount(id, type, title, message, link, dedupeKey == null ? null : dedupeKey + ":" + id);
        }
    }

    public void toEmployee(Long employeeId, String type, String title, String message, String link, String dedupeKey) {
        if (employeeId == null) {
            return;
        }
        List<Long> ids = jdbc.queryForList("SELECT id FROM user_account WHERE employee_id = ? AND status = 'ACTIVE'",
                Long.class, employeeId);
        for (Long id : ids) {
            toAccount(id, type, title, message, link, dedupeKey == null ? null : dedupeKey + ":" + id);
        }
    }
}
