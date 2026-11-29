-- V28: CCCD và số tài khoản được mã hóa ở tầng ứng dụng (AES-256-GCM, định dạng enc:v1:<base64>) nên cần cột dài hơn.
-- Việc mã hóa dữ liệu hiện có do FieldEncryptionMigrator thực hiện khi backend khởi động.
ALTER TABLE employee ALTER COLUMN national_id TYPE VARCHAR(255);
ALTER TABLE employee ALTER COLUMN bank_account_no TYPE VARCHAR(255);
