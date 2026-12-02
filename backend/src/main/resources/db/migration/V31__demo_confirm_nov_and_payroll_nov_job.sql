-- V31: Chot ky luong 11/2026 cho du lieu demo.
--   V23 co y de "diem mo" cua ky 11 (ho so BH/thue/phu cap cua part-time, thu viec, thuc tap va tham so thue 10%
--   o trang thai NEEDS_REVIEW). File nay mo phong HR/Finance xac nhan cac diem mo do cho ky 11, de ky 11 duoc tinh,
--   doi soat, duyet va khoa nhu cac ky 08-10, roi tao job cho DemoPayrollHistorySeeder chay quy trinh do (mot lan).
-- Chi tac dong vao nhan vien NV### (khong dung toi ho so do kiem thu tich hop tao ra).

-- 1. HR xac nhan ho so bao hiem / thue / phu cap co hieu luc trong thang 11/2026 (mo phong)
UPDATE insurance_profile SET status = 'CONFIRMED',
       verified_by = (SELECT a.id FROM user_account a JOIN employee e ON e.id = a.employee_id WHERE e.code = 'NV004'),
       verified_at = TIMESTAMPTZ '2026-12-02 09:00:00+07',
       note = COALESCE(note || ' – ', '') || 'HR xác nhận đối tượng/mức đóng cho kỳ 11/2026 (demo)'
WHERE status = 'NEEDS_REVIEW' AND effective_from <= DATE '2026-11-30' AND (effective_to IS NULL OR effective_to >= DATE '2026-11-01')
  AND employee_id IN (SELECT id FROM employee WHERE code LIKE 'NV%');

UPDATE tax_profile SET status = 'CONFIRMED',
       verified_by = (SELECT a.id FROM user_account a JOIN employee e ON e.id = a.employee_id WHERE e.code = 'NV004'),
       verified_at = TIMESTAMPTZ '2026-12-02 09:00:00+07',
       note = COALESCE(note || ' – ', '') || 'HR xác nhận khấu trừ thuế cho kỳ 11/2026 (demo)'
WHERE status = 'NEEDS_REVIEW' AND effective_from <= DATE '2026-11-30' AND (effective_to IS NULL OR effective_to >= DATE '2026-11-01')
  AND employee_id IN (SELECT id FROM employee WHERE code LIKE 'NV%');

UPDATE employee_allowance SET status = 'CONFIRMED'
WHERE status = 'NEEDS_REVIEW' AND effective_from <= DATE '2026-11-30' AND (effective_to IS NULL OR effective_to >= DATE '2026-11-01')
  AND employee_id IN (SELECT id FROM employee WHERE code LIKE 'NV%');

-- 2. HR/Finance xac nhan tham so khau tru 10% (OPEN-02) cho cac lan chi tra tu 11/2026 (mo phong)
UPDATE payroll_parameter SET status = 'VERIFIED_SIM', confirmed_by = 'HR Lead + Finance Manager (mô phỏng)',
       confirmed_at = DATE '2026-12-02', source_ref = source_ref || ' – HR/Finance xác nhận cho kỳ 11/2026'
WHERE code IN ('PIT_FLAT_10_THRESHOLD', 'PIT_FLAT_10_RATE') AND status = 'NEEDS_REVIEW'
  AND effective_from = DATE '2026-07-01' AND effective_to IS NULL;

-- 3. Danh dau cho DemoPayrollHistorySeeder chay quy trinh chot cong/tinh/doi soat/duyet/khoa ky 11 (mot lan).
--    Ky 11 co ngay chi tra 04/12/2026 nen chi khoa, chua danh dau da chi tra.
INSERT INTO background_job (job_type, payload, dedupe_key, status, run_after)
VALUES ('DEMO_PAYROLL_HISTORY', '{"months":[11],"year":2026}', 'demo:payroll-history:2026-11', 'PENDING', now())
ON CONFLICT (dedupe_key) DO NOTHING;
