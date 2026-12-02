-- V26: siết ràng buộc dữ liệu sau kiểm thử 29/11/2026 và bổ sung lịch nghỉ lễ 2027.

-- 1) Email không phân biệt hoa/thường: không cho hai nhân viên/tài khoản trùng email chỉ khác chữ hoa.
UPDATE employee SET work_email = lower(work_email) WHERE work_email <> lower(work_email);
CREATE UNIQUE INDEX IF NOT EXISTS uq_employee_work_email_lower ON employee (lower(work_email));
CREATE UNIQUE INDEX IF NOT EXISTS uq_user_account_email_lower ON user_account (lower(email));

-- 2) Lịch nghỉ lễ 2027 (DỰ KIẾN theo Bộ luật Lao động 2019 Điều 112; HR đối chiếu thông báo chính thức và sửa trên trang Danh mục).
--    Tết Nguyên đán 2027: mùng 1 là thứ Bảy 06/02/2027 -> nghỉ 30 Tết + 4 ngày, ngày trùng cuối tuần được nghỉ bù.
INSERT INTO holiday(holiday_date, name, paid, note) VALUES
    ('2027-01-01', 'Tết Dương lịch', TRUE, 'Dự kiến'),
    ('2027-02-05', 'Tết Nguyên đán', TRUE, 'Dự kiến - 30 Tết'),
    ('2027-02-08', 'Tết Nguyên đán', TRUE, 'Dự kiến - mùng 3'),
    ('2027-02-09', 'Tết Nguyên đán', TRUE, 'Dự kiến - mùng 4'),
    ('2027-02-10', 'Tết Nguyên đán (nghỉ bù)', TRUE, 'Dự kiến - bù mùng 1 trùng thứ Bảy'),
    ('2027-02-11', 'Tết Nguyên đán (nghỉ bù)', TRUE, 'Dự kiến - bù mùng 2 trùng Chủ nhật'),
    ('2027-04-16', 'Giỗ Tổ Hùng Vương', TRUE, 'Dự kiến - 10/3 âm lịch'),
    ('2027-04-30', 'Ngày Chiến thắng 30/4', TRUE, 'Dự kiến'),
    ('2027-05-03', 'Nghỉ bù Quốc tế Lao động', TRUE, 'Dự kiến - 01/5 trùng thứ Bảy'),
    ('2027-09-02', 'Quốc khánh', TRUE, 'Dự kiến'),
    ('2027-09-03', 'Quốc khánh (ngày liền kề)', TRUE, 'Dự kiến')
ON CONFLICT (holiday_date) DO NOTHING;
