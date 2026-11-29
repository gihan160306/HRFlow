package com.hrflow.security;

import java.util.List;
import java.util.Map;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.core.annotation.Order;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;

/** Khi khởi động: mã hóa CCCD/số tài khoản còn ở dạng chưa mã hóa (dữ liệu demo, dữ liệu cũ). Idempotent. */
@Component
@Order(1)
public class FieldEncryptionMigrator implements ApplicationRunner {

    private static final Logger log = LoggerFactory.getLogger(FieldEncryptionMigrator.class);

    private final JdbcTemplate jdbc;
    private final FieldCrypto crypto;

    public FieldEncryptionMigrator(JdbcTemplate jdbc, FieldCrypto crypto) {
        this.jdbc = jdbc;
        this.crypto = crypto;
    }

    @Override
    public void run(ApplicationArguments args) {
        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT id, national_id, bank_account_no FROM employee
                WHERE (national_id IS NOT NULL AND national_id NOT LIKE 'enc:v1:%')
                   OR (bank_account_no IS NOT NULL AND bank_account_no NOT LIKE 'enc:v1:%')
                """);
        for (Map<String, Object> r : rows) {
            jdbc.update("UPDATE employee SET national_id = ?, bank_account_no = ? WHERE id = ?",
                    crypto.encrypt((String) r.get("national_id")), crypto.encrypt((String) r.get("bank_account_no")), r.get("id"));
        }
        if (!rows.isEmpty()) {
            log.info("Đã mã hóa CCCD/số tài khoản của {} nhân viên", rows.size());
        }
    }
}
