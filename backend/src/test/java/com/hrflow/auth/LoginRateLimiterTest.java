package com.hrflow.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.Test;
import org.springframework.mock.web.MockHttpServletRequest;

import com.hrflow.common.exception.BusinessException;

class LoginRateLimiterTest {

    private final LoginRateLimiter limiter = new LoginRateLimiter("127.0.0.0/8,::1/128,172.16.0.0/12");

    private static MockHttpServletRequest req(String remote, String realIp, String xff) {
        MockHttpServletRequest r = new MockHttpServletRequest();
        r.setRemoteAddr(remote);
        if (realIp != null) {
            r.addHeader("X-Real-IP", realIp);
        }
        if (xff != null) {
            r.addHeader("X-Forwarded-For", xff);
        }
        return r;
    }

    @Test
    void directClientCannotSpoofHeaders() {
        assertEquals("203.0.113.9", limiter.clientIp(req("203.0.113.9", "1.1.1.1", "2.2.2.2")));
    }

    @Test
    void trustedProxyUsesRealIp() {
        assertEquals("203.0.113.9", limiter.clientIp(req("172.18.0.5", "203.0.113.9", "6.6.6.6, 203.0.113.9")));
    }

    @Test
    void forwardedForIsReadFromTheRight() {
        // Phần tử đầu do client tự gửi (6.6.6.6) phải bị bỏ qua.
        assertEquals("203.0.113.9", limiter.clientIp(req("172.18.0.5", null, "6.6.6.6, 203.0.113.9")));
        assertEquals("203.0.113.9", limiter.clientIp(req("127.0.0.1", null, "6.6.6.6, 203.0.113.9, 172.18.0.5")));
    }

    @Test
    void invalidHeaderFallsBackToRemote() {
        assertEquals("172.18.0.5", limiter.clientIp(req("172.18.0.5", "not-an-ip", "evil.example.com")));
    }

    @Test
    void successDoesNotResetCounter() {
        String ip = "203.0.113.10";
        for (int i = 0; i < LoginRateLimiter.MAX_FAILURES; i++) {
            limiter.recordFailure(ip);
            if (i == 10) {
                limiter.recordSuccess(ip);
            }
        }
        assertThrows(BusinessException.class, () -> limiter.check(ip));
    }
}
