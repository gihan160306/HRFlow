package com.hrflow.auth;

import java.net.InetAddress;
import java.net.UnknownHostException;
import java.util.ArrayDeque;
import java.util.Arrays;
import java.util.Deque;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;

import com.hrflow.common.exception.BusinessException;

import jakarta.servlet.http.HttpServletRequest;

/**
 * Giới hạn đăng nhập sai theo địa chỉ IP (bổ sung cho khóa tạm theo tài khoản): tối đa 50 lần sai / 15 phút / IP.
 * Hạn chế dò mật khẩu hàng loạt và việc cố tình khóa tài khoản người khác. Lưu trong bộ nhớ (một instance backend).
 *
 * <p>IP thực: chỉ đọc X-Real-IP / X-Forwarded-For khi kết nối TCP đến từ proxy tin cậy
 * ({@code hrflow.security.trusted-proxies}, mặc định loopback + dải mạng nội bộ Docker). Client gọi thẳng
 * backend không thể tự khai báo IP qua header để né giới hạn.</p>
 */
@Component
public class LoginRateLimiter {

    static final int MAX_FAILURES = 50;
    static final long WINDOW_MS = 15 * 60 * 1000L;

    private final Map<String, Deque<Long>> failures = new ConcurrentHashMap<>();
    private final List<Cidr> trustedProxies;

    public LoginRateLimiter(@Value("${hrflow.security.trusted-proxies:127.0.0.0/8,::1/128,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16}")
                            String trustedProxies) {
        this.trustedProxies = Arrays.stream(trustedProxies.split(","))
                .map(String::trim).filter(s -> !s.isEmpty()).map(Cidr::parse).toList();
    }

    public String clientIp(HttpServletRequest req) {
        String remote = req.getRemoteAddr();
        if (!isTrusted(remote)) {
            return remote;
        }
        // nginx ghi đè X-Real-IP bằng $remote_addr nên giá trị này không do client tự đặt.
        String real = req.getHeader("X-Real-IP");
        if (real != null && !real.isBlank() && isIp(real.trim())) {
            return real.trim();
        }
        // Không có X-Real-IP: duyệt X-Forwarded-For từ phải sang trái, bỏ qua các proxy tin cậy;
        // phần tử bên trái do client tự gửi nên không được tin.
        String fwd = req.getHeader("X-Forwarded-For");
        if (fwd != null && !fwd.isBlank()) {
            String[] hops = fwd.split(",");
            for (int i = hops.length - 1; i >= 0; i--) {
                String hop = hops[i].trim();
                if (!isIp(hop)) {
                    break;
                }
                if (!isTrusted(hop)) {
                    return hop;
                }
            }
        }
        return remote;
    }

    boolean isTrusted(String ip) {
        InetAddress a = parseIp(ip);
        return a != null && trustedProxies.stream().anyMatch(c -> c.contains(a));
    }

    private static boolean isIp(String s) {
        return parseIp(s) != null;
    }

    /** Chỉ nhận chuỗi IP dạng số (không tra DNS). */
    private static InetAddress parseIp(String s) {
        if (s == null || s.isBlank() || !s.matches("[0-9a-fA-F:.]+")) {
            return null;
        }
        try {
            return InetAddress.getByName(s);
        } catch (UnknownHostException e) {
            return null;
        }
    }

    private record Cidr(byte[] network, int prefix) {
        static Cidr parse(String s) {
            String[] p = s.split("/");
            InetAddress a = parseIp(p[0]);
            if (a == null) {
                throw new IllegalArgumentException("trusted-proxies không hợp lệ: " + s);
            }
            byte[] b = a.getAddress();
            return new Cidr(b, p.length > 1 ? Integer.parseInt(p[1]) : b.length * 8);
        }

        boolean contains(InetAddress ip) {
            byte[] b = ip.getAddress();
            if (b.length != network.length) {
                return false;
            }
            int full = prefix / 8;
            int rest = prefix % 8;
            for (int i = 0; i < full; i++) {
                if (b[i] != network[i]) {
                    return false;
                }
            }
            if (rest == 0) {
                return true;
            }
            int mask = (0xFF << (8 - rest)) & 0xFF;
            return (b[full] & mask) == (network[full] & mask);
        }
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

    /**
     * Đăng nhập đúng KHÔNG xóa bộ đếm của IP: nếu xóa, kẻ tấn công chỉ cần xen kẽ đăng nhập bằng tài khoản của chính mình
     * để reset giới hạn. Các lần sai tự hết hạn sau {@link #WINDOW_MS}.
     */
    public void recordSuccess(String ip) {
        // cố ý không làm gì
    }

    private static void prune(Deque<Long> q) {
        long limit = System.currentTimeMillis() - WINDOW_MS;
        while (!q.isEmpty() && q.peekFirst() < limit) {
            q.pollFirst();
        }
    }
}
