package com.hrflow.auth;

import java.util.List;
import java.util.Map;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

/** Đề nghị đặt lại mật khẩu: HR xác minh và đề nghị, Admin thực hiện. */
@RestController
public class PasswordResetController {

    public record CreateRequest(@NotNull Long employeeId, @NotBlank String verificationMethod, @NotBlank String note) {
    }

    public record ProcessRequest(String note) {
    }

    public record RejectRequest(@NotBlank String reason) {
    }

    private final PasswordResetRequestService service;

    public PasswordResetController(PasswordResetRequestService service) {
        this.service = service;
    }

    @GetMapping("/api/v1/password-reset-requests")
    public List<Map<String, Object>> list() {
        return service.list();
    }

    @PostMapping("/api/v1/password-reset-requests")
    @ResponseStatus(HttpStatus.CREATED)
    public Map<String, Object> create(@Valid @RequestBody CreateRequest r) {
        return service.create(r.employeeId(), r.verificationMethod(), r.note());
    }

    @PostMapping("/api/v1/password-reset-requests/{id}/process")
    public Map<String, Object> process(@PathVariable long id, @RequestBody(required = false) ProcessRequest r) {
        return service.process(id, r == null ? null : r.note());
    }

    @PostMapping("/api/v1/password-reset-requests/{id}/reject")
    public Map<String, Object> reject(@PathVariable long id, @Valid @RequestBody RejectRequest r) {
        return service.reject(id, r.reason());
    }
}
