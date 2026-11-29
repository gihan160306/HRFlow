package com.hrflow.auth;

import java.util.Map;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.hrflow.security.Principals;

import jakarta.validation.Valid;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;

@RestController
@RequestMapping("/api/v1/auth")
public class AuthController {

    public record LoginRequest(@NotBlank @Email String email, @NotBlank String password) {
    }

    public record ChangePasswordRequest(@NotBlank String currentPassword, @NotBlank String newPassword) {
    }

    private final AuthService service;
    private final LoginRateLimiter limiter;

    public AuthController(AuthService service, LoginRateLimiter limiter) {
        this.service = service;
        this.limiter = limiter;
    }

    @PostMapping("/login")
    public Map<String, Object> login(@Valid @RequestBody LoginRequest r, jakarta.servlet.http.HttpServletRequest req) {
        String ip = LoginRateLimiter.clientIp(req);
        limiter.check(ip);
        try {
            Map<String, Object> out = service.login(r.email().trim(), r.password());
            limiter.recordSuccess(ip);
            return out;
        } catch (com.hrflow.common.exception.BusinessException ex) {
            limiter.recordFailure(ip);
            throw ex;
        }
    }

    @GetMapping("/me")
    public Map<String, Object> me() {
        return service.me(Principals.current().userId());
    }

    @PostMapping("/change-password")
    public Map<String, Object> changePassword(@Valid @RequestBody ChangePasswordRequest r) {
        return service.changePassword(r.currentPassword(), r.newPassword());
    }

    @PostMapping("/logout")
    public ResponseEntity<Void> logout() {
        service.logout();
        return ResponseEntity.noContent().build();
    }

    @PostMapping("/refresh")
    public Map<String, Object> refresh() {
        return service.refresh();
    }
}
