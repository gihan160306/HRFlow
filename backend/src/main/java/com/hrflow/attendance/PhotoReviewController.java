package com.hrflow.attendance;

import java.time.LocalDate;
import java.util.List;
import java.util.Map;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

/** Hậu kiểm ảnh minh chứng chấm công (chỉ HR). */
@RestController
public class PhotoReviewController {

    public record CreateRequest(@NotNull LocalDate fromDate, @NotNull LocalDate toDate, @NotNull Double percent, String note) {
    }

    public record DecisionRequest(@NotBlank String result, String note) {
    }

    public record ResolveRequest(@NotBlank String note) {
    }

    private final PhotoReviewService service;

    public PhotoReviewController(PhotoReviewService service) {
        this.service = service;
    }

    @GetMapping("/api/v1/attendance/photo-reviews")
    public List<Map<String, Object>> list() {
        return service.list();
    }

    @PostMapping("/api/v1/attendance/photo-reviews")
    @ResponseStatus(HttpStatus.CREATED)
    public Map<String, Object> create(@Valid @RequestBody CreateRequest r) {
        return service.create(r.fromDate(), r.toDate(), r.percent(), r.note());
    }

    @GetMapping("/api/v1/attendance/photo-reviews/report")
    public Map<String, Object> report(@RequestParam(required = false) LocalDate from, @RequestParam(required = false) LocalDate to) {
        return service.report(from, to);
    }

    @GetMapping("/api/v1/attendance/photo-reviews/{id}")
    public Map<String, Object> detail(@PathVariable long id) {
        return service.detail(id);
    }

    @PostMapping("/api/v1/attendance/photo-reviews/{id}/items/{itemId}/decision")
    public Map<String, Object> decide(@PathVariable long id, @PathVariable long itemId, @Valid @RequestBody DecisionRequest r) {
        return service.decide(id, itemId, r.result(), r.note());
    }

    @PostMapping("/api/v1/attendance/photo-reviews/{id}/items/{itemId}/resolve")
    public Map<String, Object> resolve(@PathVariable long id, @PathVariable long itemId, @Valid @RequestBody ResolveRequest r) {
        return service.resolve(id, itemId, r.note());
    }
}
