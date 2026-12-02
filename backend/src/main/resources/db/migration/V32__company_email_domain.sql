-- Doi ten mien email demo (hnqmedia.example) sang ten mien that cua cong ty (hnqmedia.com).
-- Quy uoc: <ma nhan vien viet thuong>@hnqmedia.com. Cac migration V20-V25 giu nguyen de khong lech checksum Flyway.
UPDATE employee
SET work_email = regexp_replace(work_email, '@hnqmedia\.example$', '@hnqmedia.com')
WHERE work_email LIKE '%@hnqmedia.example';

UPDATE user_account
SET email = regexp_replace(email, '@hnqmedia\.example$', '@hnqmedia.com')
WHERE email LIKE '%@hnqmedia.example';
