package com.hrflow.common.mail;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class EmailServiceTest {

    private final EmailService service = new EmailService(null, null, true, "no-reply@hnqmedia.com", "http://localhost:3000/", "");

    @Test
    void rendersGreetingTitleMessageAndLink() {
        String html = service.render("Nguyễn Thanh Tâm", "Đơn nghỉ được duyệt", "Đơn nghỉ 2026-12-14 đã được duyệt", "/leave-requests/me");
        assertTrue(html.contains("Nguyễn Thanh Tâm"));
        assertTrue(html.contains("Đơn nghỉ được duyệt"));
        assertTrue(html.contains("href=\"http://localhost:3000/leave-requests/me\""));
    }

    @Test
    void escapesHtmlSoUserDataCannotInjectMarkup() {
        String html = service.render("<b>x</b>", "<script>alert(1)</script>", "a & b \"c\"", null);
        assertFalse(html.contains("<script>"));
        assertTrue(html.contains("&lt;script&gt;"));
        assertTrue(html.contains("a &amp; b &quot;c&quot;"));
        assertTrue(html.contains("href=\"http://localhost:3000\""));
    }
}
