package com.hrflow.common;

import java.sql.Timestamp;
import java.time.Instant;
import java.time.LocalDate;
import java.util.List;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.context.event.ApplicationReadyEvent;
import org.springframework.context.event.EventListener;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

import com.hrflow.common.util.Vn;
import com.hrflow.hr.ContractController;
import com.hrflow.leave.LeaveService;

/**
 * Job nền hằng ngày (00:05 giờ Việt Nam và một lần khi khởi động):
 * <ul>
 *   <li>Nhân viên tới ngày nghỉ việc -> TERMINATED (HR có thể nhập trước ngày nghỉ);</li>
 *   <li>Hợp đồng: DRAFT tới ngày bắt đầu -> ACTIVE, quá hạn -> EXPIRED, tới ngày chấm dứt -> TERMINATED;</li>
 *   <li>Điều chuyển (phòng ban/chức danh/quản lý) có hiệu lực tương lai -> áp vào hồ sơ khi tới ngày;</li>
 *   <li>Cấp quỹ phép năm hiện tại (và năm sau từ tháng 12) cho nhân viên đang làm việc.</li>
 * </ul>
 * Mỗi bước idempotent; kết quả ghi vào job_run_log.
 */
@Component
public class DailyJobs {

    private static final Logger log = LoggerFactory.getLogger(DailyJobs.class);

    private final JdbcTemplate jdbc;
    private final LeaveService leave;
    private final com.hrflow.common.audit.NotificationService notifications;

    public DailyJobs(JdbcTemplate jdbc, LeaveService leave, com.hrflow.common.audit.NotificationService notifications) {
        this.jdbc = jdbc;
        this.leave = leave;
        this.notifications = notifications;
    }

    @EventListener(ApplicationReadyEvent.class)
    public void onStartup() {
        runSafely("startup");
    }

    @Scheduled(cron = "0 5 0 * * *", zone = "Asia/Ho_Chi_Minh")
    public void nightly() {
        runSafely("nightly");
    }

    private void runSafely(String trigger) {
        Instant started = Instant.now();
        String result = "SUCCESS";
        String message;
        try {
            message = run();
        } catch (RuntimeException ex) {
            log.error("Job hằng ngày lỗi", ex);
            result = "FAILED";
            message = ex.getClass().getSimpleName() + ": " + ex.getMessage();
        }
        jdbc.update("INSERT INTO job_run_log(job_name, run_key, started_at, finished_at, result, message) VALUES (?, ?, ?, ?, ?, ?)",
                "DAILY_MAINTENANCE", trigger + ":" + Vn.today(), Timestamp.from(started), Timestamp.from(Instant.now()), result,
                message.length() > 1900 ? message.substring(0, 1900) : message);
    }

    @Transactional
    public String run() {
        int terminated = jdbc.update("""
                UPDATE employee SET status = 'TERMINATED', version = version + 1
                WHERE status <> 'TERMINATED' AND termination_date IS NOT NULL AND termination_date <= current_date
                """);
        ContractController.refreshStatuses(jdbc);
        int assigned = jdbc.update("""
                UPDATE employee e SET department_id = a.department_id, job_title_id = a.job_title_id, manager_id = a.manager_id,
                       version = e.version + 1
                FROM employee_assignment a
                WHERE a.employee_id = e.id AND a.effective_from <= current_date
                  AND (a.effective_to IS NULL OR a.effective_to >= current_date)
                  AND (e.department_id <> a.department_id OR e.job_title_id <> a.job_title_id
                       OR e.manager_id IS DISTINCT FROM a.manager_id)
                """);
        LocalDate today = Vn.today();
        List<Long> active = jdbc.queryForList("SELECT id FROM employee WHERE status IN ('ACTIVE', 'ON_LEAVE')", Long.class);
        int balances = 0;
        for (Long id : active) {
            if (leave.ensureBalance(id, today.getYear()) != null) {
                balances++;
            }
            if (today.getMonthValue() == 12) {
                leave.ensureBalance(id, today.getYear() + 1);
            }
        }
        // Cảnh báo HR (thông báo + email) một bản tổng hợp mỗi ngày về hợp đồng hết hạn trong 30 ngày tới
        List<java.util.Map<String, Object>> expiringList = jdbc.queryForList("""
                SELECT e.code, e.full_name, c.end_date FROM contract c JOIN employee e ON e.id = c.employee_id
                WHERE c.status = 'ACTIVE' AND c.end_date BETWEEN current_date AND current_date + 30 AND e.status <> 'TERMINATED'
                ORDER BY c.end_date, e.code
                """);
        int expiring = expiringList.size();
        if (expiring > 0) {
            StringBuilder names = new StringBuilder();
            java.time.format.DateTimeFormatter dmy = java.time.format.DateTimeFormatter.ofPattern("dd/MM/yyyy");
            for (int k = 0; k < Math.min(5, expiring); k++) {
                java.util.Map<String, Object> c = expiringList.get(k);
                names.append(k == 0 ? "" : "; ").append(c.get("code")).append(" ").append(c.get("full_name")).append(" (")
                        .append(((java.sql.Date) c.get("end_date")).toLocalDate().format(dmy)).append(")");
            }
            notifications.toRole("HR", "CONTRACT_EXPIRING", "Hợp đồng sắp hết hạn",
                    "Có " + expiring + " hợp đồng hết hạn trong 30 ngày tới: " + names + (expiring > 5 ? "; …" : ""),
                    "/contracts", "contract-expiring:" + today);
        }
        return "Hợp đồng sắp hết hạn: " + expiring + "; nghỉ việc tới hạn: " + terminated + "; điều chuyển áp dụng: " + assigned + "; quỹ phép bảo đảm: " + balances;
    }
}
