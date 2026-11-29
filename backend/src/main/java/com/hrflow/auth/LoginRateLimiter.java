package com.hrflow.auth;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;

import com.hrflow.common.exception.BusinessException;

import jakarta.servlet.http.HttpServletRequest;

/**
 * Giới hạn đăng nhập sai theo địa chỉ IP (bổ sung cho khóa tạm theo tài khoản): tối đa 50 lần sai / 15 phút / IP.
 * Hạn chế dò mật khẩu hàng loạt và việc cố tình khóa tài khoản người khác. Lưu trong bộ nhớ (một instance backend).
 */
@Component
public class LoginRateLimiter {

    static final int MAX_FAILURES = 50;
    static final long WINDOW_MS = 15 * 60 * 1000L;

    private final Map<String, Deque<Long>> failures = new ConcurrentHashMap<>();

    public static String clientIp(HttpServletRequest req) {
        String fwd = req.getHeader("X-Forwarded-For");
        if (fwd != null && !fwd.isBlank()) {
            return fwd.split(",")[0].trim();
        }
        String real = req.getHeader("X-Real-IP");
        return real != null && !real.isBlank() ? real.trim() : req.getRemoteAddr();
    }

    public void check(String ip) {
        Deque<Long> q = failures.get(ip);
        if (q == null) {
            return;
        }
        synchronized (q) {
            prune(q);
            if (q.size() >= MAX_FAILURES) {
                long waitMin = Math.max(1, (q.peekFirst() + WINDOW_MS - System.currentTimeMillis()) / 60000 + 1);
                throw new BusinessException(HttpStatus.TOO_MANY_REQUESTS, "TOO_MANY_ATTEMPTS",
                        "Đăng nhập sai quá nhiều lần từ thiết bị này. Vui lòng thử lại sau khoảng " + waitMin + " phút.");
            }
        }
    }

    public void recordFailure(String ip) {
        Deque<Long> q = failures.computeIfAbsent(ip, k -> new ArrayDeque<>());
        synchronized (q) {
            prune(q);
            q.addLast(System.currentTimeMillis());
        }
        if (failures.size() > 10_000) {
            failures.entrySet().removeIf(e -> {
                synchronized (e.getValue()) {
                    prune(e.getValue());
                    return e.getValue().isEmpty();
                }
            });
        }
    }

    public void recordSuccess(String ip) {
        failures.remove(ip);
    }

    private static void prune(Deque<Long> q) {
        long limit = System.currentTimeMillis() - WINDOW_MS;
        while (!q.isEmpty() && q.peekFirst() < limit) {
            q.pollFirst();
        }
    }
}
