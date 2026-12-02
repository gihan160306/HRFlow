package com.hrflow.common.mail;

import java.time.Duration;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.HttpClientErrorException;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

import com.hrflow.common.exception.BusinessException;
import com.hrflow.common.exception.ResourceNotFoundException;
import com.hrflow.common.response.PageResponse;
import com.hrflow.security.Principals;

/**
 * Hộp thư riêng khi demo: mỗi người chỉ xem thư gửi tới email của tài khoản đang đăng nhập.
 * Thư thật vẫn đi qua SMTP tới Mailpit; backend đọc lại qua API của Mailpit (chỉ trong mạng Docker)
 * và lọc đúng địa chỉ người nhận, nên người dùng không cần (và không nên) mở thẳng giao diện Mailpit.
 * Khi chạy SMTP thật thì để trống MAILBOX_API_URL: hộp thư tắt, nút Email mở webmail.
 */
@RestController
public class MailboxController {

    private static final Logger log = LoggerFactory.getLogger(MailboxController.class);
    /** Số thư tối đa đọc từ Mailpit cho một người (đủ cho demo). */
    static final int MAX_FETCH = 500;

    private final RestClient client;

    public MailboxController(@Value("${hrflow.mail.mailbox-api-url:}") String apiUrl) {
        String url = apiUrl == null ? "" : apiUrl.trim().replaceAll("/+$", "");
        if (url.isEmpty()) {
            this.client = null;
        } else {
            SimpleClientHttpRequestFactory f = new SimpleClientHttpRequestFactory();
            f.setConnectTimeout(Duration.ofSeconds(3));
            f.setReadTimeout(Duration.ofSeconds(5));
            this.client = RestClient.builder().baseUrl(url).requestFactory(f).build();
        }
    }

    @GetMapping("/api/v1/mailbox/status")
    public Map<String, Object> status() {
        return Map.of("enabled", client != null, "address", Principals.current().email());
    }

    @GetMapping("/api/v1/mailbox/messages")
    public PageResponse<Map<String, Object>> messages(@RequestParam(defaultValue = "0") int page,
                                                      @RequestParam(defaultValue = "20") int size) {
        String me = myAddress();
        int sz = Math.min(Math.max(size, 1), 100);
        int pg = Math.max(page, 0);
        Map<?, ?> res = call(c -> c.get()
                .uri(u -> u.path("/api/v1/search").queryParam("query", "to:\"" + me + "\"").queryParam("limit", MAX_FETCH).build())
                .retrieve().body(Map.class));
        List<Map<String, Object>> mine = new ArrayList<>();
        if (res != null && res.get("messages") instanceof List<?> list) {
            for (Object o : list) {
                // Mailpit tìm "to:" theo chuỗi con, nên lọc lại đúng địa chỉ người nhận.
                if (o instanceof Map<?, ?> m && sentTo(m, me)) {
                    Map<String, Object> row = new LinkedHashMap<>();
                    row.put("id", m.get("ID"));
                    row.put("from", address(m.get("From")));
                    row.put("subject", m.get("Subject"));
                    row.put("snippet", m.get("Snippet"));
                    row.put("read", Boolean.TRUE.equals(m.get("Read")));
                    row.put("createdAt", m.get("Created"));
                    mine.add(row);
                }
            }
        }
        int from = Math.min(pg * sz, mine.size());
        return PageResponse.of(mine.subList(from, Math.min(from + sz, mine.size())), pg, sz, mine.size());
    }

    @GetMapping("/api/v1/mailbox/messages/{id}")
    public Map<String, Object> message(@PathVariable String id) {
        String me = myAddress();
        if (!id.matches("[A-Za-z0-9_-]{1,64}")) {
            throw new ResourceNotFoundException("Không tìm thấy thư");
        }
        Map<?, ?> m;
        try {
            m = call(c -> c.get().uri("/api/v1/message/{id}", id).retrieve().body(Map.class));
        } catch (HttpClientErrorException.NotFound e) {
            m = null;
        }
        // Thư của người khác trả 404 như thư không tồn tại, không để lộ là có thư đó.
        if (m == null || !sentTo(m, me)) {
            throw new ResourceNotFoundException("Không tìm thấy thư");
        }
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("id", m.get("ID"));
        out.put("from", address(m.get("From")));
        out.put("to", me);
        out.put("subject", m.get("Subject"));
        out.put("date", m.get("Date"));
        out.put("html", m.get("HTML"));
        out.put("text", m.get("Text"));
        return out;
    }

    private String myAddress() {
        if (client == null) {
            throw new BusinessException(HttpStatus.SERVICE_UNAVAILABLE, "MAILBOX_DISABLED", "Hộp thư demo chưa bật (dùng webmail của công ty)");
        }
        String email = Principals.current().email();
        if (email == null || email.isBlank()) {
            throw BusinessException.forbidden("NO_EMAIL", "Tài khoản không có email");
        }
        return email.trim().toLowerCase(Locale.ROOT);
    }

    private <T> T call(java.util.function.Function<RestClient, T> fn) {
        try {
            return fn.apply(client);
        } catch (HttpClientErrorException.NotFound e) {
            throw e;
        } catch (RestClientException e) {
            log.warn("Không đọc được hộp thư Mailpit: {}", e.getMessage());
            throw new BusinessException(HttpStatus.SERVICE_UNAVAILABLE, "MAILBOX_UNAVAILABLE", "Không kết nối được máy chủ thư, thử lại sau");
        }
    }

    static boolean sentTo(Map<?, ?> message, String address) {
        if (message.get("To") instanceof List<?> to) {
            for (Object r : to) {
                if (address.equalsIgnoreCase(address(r))) {
                    return true;
                }
            }
        }
        return false;
    }

    static String address(Object party) {
        if (party instanceof Map<?, ?> p && p.get("Address") instanceof String a) {
            return a.trim();
        }
        return "";
    }
}
