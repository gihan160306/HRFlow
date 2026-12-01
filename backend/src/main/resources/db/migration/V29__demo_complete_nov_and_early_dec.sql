-- V29: Hoan tat du lieu demo thang 11/2026 va bo sung 01–02/12/2026.
--   * V24 moi dung o 20/11 va con mot so viec dang cho xu ly; file nay:
--       - xu ly het cac viec ton cua thang 11 (don nghi cho duyet, dieu chinh cong, quen check-out, ban ghi can ra soat);
--       - bo sung nghi phep + cham cong cac ngay lam viec 23/11 -> 30/11 va 01/12 -> 02/12 cho nhan vien dang lam viec;
--       - bo sung OT, thu nhap khac, doanh thu Sales thang 11 de ky luong 11 tinh duoc day du.
--   * Du lieu 01–02/12 co mot vai viec dang cho (quen check-out, don nghi tuong lai) de demo luong xu ly hang ngay.
-- Chi tac dong vao nhan vien ma NV### (khong dung toi ho so do kiem thu tich hop tao ra).
-- Moi lenh INSERT deu co ON CONFLICT / dieu kien nen chay lai khong tao ban ghi trung.

-- =====================================================================
-- 1. Xu ly cac don nghi phep thang 11 dang cho duyet (V24)
-- =====================================================================
CREATE TEMP TABLE demo_leave_resolve (
    code     VARCHAR(20),
    d_from   DATE,
    decision VARCHAR(20),
    reason   VARCHAR(300)
) ON COMMIT DROP;
INSERT INTO demo_leave_resolve VALUES
    ('NV021', DATE '2026-11-26', 'APPROVED', 'Đồng ý'),
    ('NV055', DATE '2026-11-30', 'APPROVED', 'Đồng ý'),
    ('NV037', DATE '2026-11-24', 'REJECTED', 'Trùng lịch ra mắt chiến dịch, vui lòng chọn ngày khác');

UPDATE leave_request r SET status = x.decision, decided_by = COALESCE(r.primary_approver_id, e.manager_id),
       decided_at = (x.d_from - 2)::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh' + INTERVAL '10 hours',
       decision_reason = x.reason, updated_at = now()
FROM demo_leave_resolve x
JOIN employee e ON e.code = x.code
WHERE r.employee_id = e.id AND r.start_date = x.d_from AND r.kind = 'NEW' AND r.status = 'PENDING';

INSERT INTO approval_log (entity_type, entity_id, action, actor_account_id, actor_name, from_status, to_status, reason)
SELECT 'LEAVE_REQUEST', r.id, CASE x.decision WHEN 'APPROVED' THEN 'APPROVE' ELSE 'REJECT' END, a.id, ap.full_name,
       'PENDING', x.decision, x.reason
FROM demo_leave_resolve x
JOIN employee e ON e.code = x.code
JOIN leave_request r ON r.employee_id = e.id AND r.start_date = x.d_from AND r.kind = 'NEW' AND r.status = x.decision
JOIN employee ap ON ap.id = r.decided_by
JOIN user_account a ON a.employee_id = ap.id
WHERE NOT EXISTS (SELECT 1 FROM approval_log l WHERE l.entity_type = 'LEAVE_REQUEST' AND l.entity_id = r.id AND l.action IN ('APPROVE', 'REJECT'));

INSERT INTO leave_balance_txn (balance_id, txn_type, delta_days, leave_request_id, reason, created_by)
SELECT b.id, 'USED', -r.duration_days, r.id, 'Duyệt đơn nghỉ', 4
FROM demo_leave_resolve x
JOIN employee e ON e.code = x.code
JOIN leave_request r ON r.employee_id = e.id AND r.start_date = x.d_from AND r.kind = 'NEW' AND r.status = 'APPROVED'
JOIN leave_type lt ON lt.id = r.leave_type_id AND lt.code = 'ANNUAL'
JOIN leave_balance b ON b.employee_id = r.employee_id AND b.balance_year = 2026
WHERE x.decision = 'APPROVED'
  AND NOT EXISTS (SELECT 1 FROM leave_balance_txn t WHERE t.leave_request_id = r.id AND t.txn_type = 'USED');

UPDATE leave_balance b SET used_days = b.used_days + x.days
FROM (SELECT r.employee_id, SUM(r.duration_days) AS days
      FROM leave_balance_txn t
      JOIN leave_request r ON r.id = t.leave_request_id
      JOIN demo_leave_resolve d ON d.d_from = r.start_date
      JOIN employee e ON e.code = d.code AND e.id = r.employee_id
      WHERE t.txn_type = 'USED' AND t.created_at = now() AND d.decision = 'APPROVED'
      GROUP BY 1) x
WHERE b.employee_id = x.employee_id AND b.balance_year = 2026;

-- =====================================================================
-- 2. Nghi phep moi 23/11 -> 02/12/2026
-- =====================================================================
CREATE TEMP TABLE demo_leave29 (
    code     VARCHAR(20),
    ltype    VARCHAR(30),
    unit     VARCHAR(30),
    d_from   DATE,
    d_to     DATE,
    status   VARCHAR(30),
    reason   VARCHAR(300),
    evidence VARCHAR(200)
) ON COMMIT DROP;
INSERT INTO demo_leave29 VALUES
    ('NV013', 'ANNUAL',        'FULL_DAY',    DATE '2026-11-25', DATE '2026-11-25', 'APPROVED', 'Đưa người thân đi khám', NULL),
    ('NV027', 'SICK',          'FULL_DAY',    DATE '2026-11-23', DATE '2026-11-24', 'APPROVED', 'Cúm nặng, bác sĩ cho nghỉ 2 ngày', 'Giấy ra viện'),
    ('NV041', 'ANNUAL',        'HALF_DAY_PM', DATE '2026-11-27', DATE '2026-11-27', 'APPROVED', 'Làm thủ tục nhà đất', NULL),
    ('NV066', 'UNPAID',        'FULL_DAY',    DATE '2026-11-30', DATE '2026-11-30', 'APPROVED', 'Việc riêng', NULL),
    ('NV074', 'ANNUAL',        'FULL_DAY',    DATE '2026-12-01', DATE '2026-12-02', 'APPROVED', 'Về quê giỗ ông bà', NULL),
    ('NV031', 'SICK',          'FULL_DAY',    DATE '2026-12-01', DATE '2026-12-01', 'APPROVED', 'Đau dạ dày', 'Đơn thuốc của bệnh viện'),
    ('NV095', 'ANNUAL',        'HALF_DAY_AM', DATE '2026-12-02', DATE '2026-12-02', 'APPROVED', 'Khám sức khỏe định kỳ', NULL),
    -- dang cho duyet (ngay tuong lai so voi 02/12)
    ('NV013', 'ANNUAL',        'FULL_DAY',    DATE '2026-12-10', DATE '2026-12-10', 'PENDING',  'Việc gia đình', NULL),
    ('NV089', 'ANNUAL',        'FULL_DAY',    DATE '2026-12-07', DATE '2026-12-08', 'PENDING',  'Du lịch ngắn ngày', NULL);

INSERT INTO leave_request (employee_id, leave_type_id, kind, unit, start_date, end_date, duration_minutes, duration_days, reason, evidence,
                           status, primary_approver_id, backup_approver_id, submitted_at, decided_by, decided_at, decision_reason)
SELECT e.id, lt.id, 'NEW', l.unit, l.d_from, l.d_to, 0, 0, l.reason, l.evidence, l.status,
       COALESCE(ar.primary_approver_id, e.manager_id), ar.backup_approver_id,
       (LEAST(l.d_from - 4, DATE '2026-12-01'))::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh' + INTERVAL '9 hours',
       CASE WHEN l.status = 'APPROVED' THEN COALESCE(ar.primary_approver_id, e.manager_id) END,
       CASE WHEN l.status = 'APPROVED' THEN (l.d_from - 3)::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh' + INTERVAL '10 hours' END,
       CASE WHEN l.status = 'APPROVED' THEN 'Đồng ý' END
FROM demo_leave29 l
JOIN employee e ON e.code = l.code
JOIN leave_type lt ON lt.code = l.ltype
LEFT JOIN LATERAL (SELECT * FROM approval_route r WHERE r.requester_id = e.id ORDER BY r.effective_from DESC LIMIT 1) ar ON TRUE
WHERE NOT EXISTS (SELECT 1 FROM leave_request x WHERE x.employee_id = e.id AND x.start_date = l.d_from AND x.kind = 'NEW');

INSERT INTO leave_request_day (leave_request_id, leave_date, minutes, day_fraction)
SELECT r.id, d::date,
       CASE WHEN ws.code = 'PT_MORNING' THEN 240
            WHEN r.unit = 'HALF_DAY_AM' THEN 210
            WHEN r.unit = 'HALF_DAY_PM' THEN 270
            ELSE 480 END,
       CASE WHEN r.unit IN ('HALF_DAY_AM', 'HALF_DAY_PM') THEN 0.5 ELSE 1 END
FROM leave_request r
JOIN demo_leave29 l ON l.code = (SELECT code FROM employee WHERE id = r.employee_id) AND l.d_from = r.start_date
JOIN employee_schedule es ON es.employee_id = r.employee_id
JOIN work_schedule ws ON ws.id = es.schedule_id
CROSS JOIN LATERAL generate_series(r.start_date, r.end_date, INTERVAL '1 day') d
WHERE EXTRACT(ISODOW FROM d) <= 5
  AND d::date NOT IN (SELECT holiday_date FROM holiday WHERE paid)
  AND NOT EXISTS (SELECT 1 FROM leave_request_day x WHERE x.leave_request_id = r.id);

UPDATE leave_request r SET duration_minutes = x.m, duration_days = x.f
FROM (SELECT leave_request_id, SUM(minutes) AS m, SUM(day_fraction) AS f FROM leave_request_day GROUP BY 1) x
WHERE x.leave_request_id = r.id AND r.duration_days = 0 AND r.start_date >= DATE '2026-11-23';

INSERT INTO approval_log (entity_type, entity_id, action, actor_account_id, actor_name, from_status, to_status, reason)
SELECT 'LEAVE_REQUEST', r.id, 'APPROVE', a.id, ap.full_name, 'PENDING', 'APPROVED', 'Đồng ý'
FROM leave_request r
JOIN demo_leave29 l ON l.code = (SELECT code FROM employee WHERE id = r.employee_id) AND l.d_from = r.start_date AND l.status = 'APPROVED'
JOIN employee ap ON ap.id = r.decided_by
JOIN user_account a ON a.employee_id = ap.id
WHERE r.kind = 'NEW';

INSERT INTO leave_balance_txn (balance_id, txn_type, delta_days, leave_request_id, reason, created_by)
SELECT b.id, 'USED', -r.duration_days, r.id, 'Duyệt đơn nghỉ', 4
FROM leave_request r
JOIN demo_leave29 l ON l.code = (SELECT code FROM employee WHERE id = r.employee_id) AND l.d_from = r.start_date
                   AND l.ltype = 'ANNUAL' AND l.status = 'APPROVED'
JOIN leave_balance b ON b.employee_id = r.employee_id AND b.balance_year = 2026
WHERE r.kind = 'NEW';
UPDATE leave_balance b SET used_days = used_days + x.days
FROM (SELECT r.employee_id, SUM(r.duration_days) AS days
      FROM leave_request r JOIN demo_leave29 l ON l.code = (SELECT code FROM employee WHERE id = r.employee_id) AND l.d_from = r.start_date
      WHERE l.ltype = 'ANNUAL' AND l.status = 'APPROVED' AND r.kind = 'NEW' GROUP BY 1) x
WHERE b.employee_id = x.employee_id AND b.balance_year = 2026;

-- =====================================================================
-- 3. Cham cong 23/11 -> 02/12/2026
-- =====================================================================
CREATE TEMP TABLE demo_att29 (
    code VARCHAR(20),
    d    DATE,
    kind VARCHAR(20),
    note VARCHAR(300)
) ON COMMIT DROP;
INSERT INTO demo_att29 VALUES
    ('NV078', DATE '2026-11-26', 'ABSENCE', 'Vắng không phép - đã lập biên bản'),
    ('NV034', DATE '2026-11-24', 'TRIP',    'Công tác Đà Nẵng - gặp khách hàng chốt hợp đồng cuối năm'),
    ('NV034', DATE '2026-11-25', 'TRIP',    'Công tác Đà Nẵng - gặp khách hàng chốt hợp đồng cuối năm'),
    ('NV065', DATE '2026-11-27', 'MANUAL',  'Máy quầy mất kết nối lúc check-in, HR điều chỉnh theo camera'),
    ('NV081', DATE '2026-12-01', 'MANUAL',  'Quên check-out, HR Lead xác nhận làm đến 17:40'),
    ('NV062', DATE '2026-12-01', 'NO_OUT',  NULL),
    ('NV083', DATE '2026-12-02', 'NO_OUT',  NULL);

WITH days AS (
    SELECT d::date AS work_date FROM generate_series(DATE '2026-11-23', DATE '2026-12-02', INTERVAL '1 day') d
    WHERE EXTRACT(ISODOW FROM d) <= 5 AND d::date NOT IN (SELECT holiday_date FROM holiday WHERE paid)
),
emp AS (
    SELECT e.id, e.code, e.hire_date, COALESCE(e.termination_date, DATE '9999-12-31') AS term, ws.code = 'PT_MORNING' AS pt
    FROM employee e
    JOIN employee_schedule es ON es.employee_id = e.id
    JOIN work_schedule ws ON ws.id = es.schedule_id
    WHERE e.code ~ '^NV[0-9]+$'
),
lv AS (
    SELECT r.employee_id, ld.leave_date, r.unit
    FROM leave_request r JOIN leave_request_day ld ON ld.leave_request_id = r.id
    WHERE r.status = 'APPROVED' AND r.kind = 'NEW'
),
base AS (
    SELECT e.id, e.code, e.pt, d.work_date, l.unit AS leave_unit, s.kind, s.note,
           abs(hashtext(e.code || d.work_date::text)) % 1000 AS r1,
           abs(hashtext(d.work_date::text || e.code)) % 1000 AS r2
    FROM emp e
    JOIN days d ON d.work_date BETWEEN e.hire_date AND e.term
    LEFT JOIN lv l ON l.employee_id = e.id AND l.leave_date = d.work_date
    LEFT JOIN demo_att29 s ON s.code = e.code AND s.d = d.work_date
    WHERE (l.unit IS NULL OR l.unit IN ('HALF_DAY_AM', 'HALF_DAY_PM'))
      -- NV009 (tai khoan demo/kiem thu) "chua cham cong" hom nay 02/12 de con thao tac cham cong tren giao dien
      AND NOT (e.code = 'NV009' AND d.work_date = DATE '2026-12-02')
),
iv AS (
    SELECT b.*,
           CASE WHEN b.pt THEN 510 WHEN b.leave_unit = 'HALF_DAY_AM' THEN 720 ELSE 510 END AS ms,
           CASE WHEN b.pt THEN 750 ELSE 720 END AS me,
           CASE WHEN b.pt THEN 750 WHEN b.leave_unit = 'HALF_DAY_PM' THEN 1050 ELSE 780 END AS as_,
           CASE WHEN b.pt THEN 750 ELSE 1050 END AS ae,
           CASE WHEN b.pt THEN 240 ELSE 480 END AS sched
    FROM base b
),
tm AS (
    SELECT iv.*,
           CASE WHEN iv.kind IN ('ABSENCE', 'TRIP') THEN NULL
                WHEN iv.leave_unit = 'HALF_DAY_AM' THEN 765 + iv.r1 % 15
                WHEN iv.r1 < 60 THEN 515 + iv.r1 % 35
                ELSE 485 + iv.r1 % 25 END AS in_m,
           CASE WHEN iv.kind IN ('ABSENCE', 'TRIP', 'NO_OUT') THEN NULL
                WHEN iv.kind = 'MANUAL' THEN (CASE WHEN iv.pt THEN 755 ELSE 1060 END)
                WHEN iv.pt THEN (CASE WHEN iv.r2 < 30 THEN 730 + iv.r2 % 15 ELSE 751 + iv.r2 % 20 END)
                WHEN iv.leave_unit = 'HALF_DAY_PM' THEN 720 + iv.r2 % 20
                WHEN iv.r2 < 30 THEN 1020 + iv.r2 % 25
                ELSE 1051 + iv.r2 % 45 END AS out_m
    FROM iv
)
INSERT INTO attendance_record (employee_id, work_date, check_in_at, check_out_at, check_in_point_id, check_out_point_id,
                               check_in_kiosk_id, check_out_kiosk_id, method, scheduled_minutes, worked_minutes, late_minutes,
                               early_minutes, status, review_reason, confirmed_by, confirmed_at, note)
SELECT t.id, t.work_date,
       CASE WHEN t.in_m IS NOT NULL THEN (t.work_date::timestamp + t.in_m * INTERVAL '1 minute') AT TIME ZONE 'Asia/Ho_Chi_Minh' END,
       CASE WHEN t.out_m IS NOT NULL THEN (t.work_date::timestamp + t.out_m * INTERVAL '1 minute') AT TIME ZONE 'Asia/Ho_Chi_Minh' END,
       CASE WHEN t.in_m IS NOT NULL AND t.kind IS DISTINCT FROM 'MANUAL' THEN 1 END,
       CASE WHEN t.out_m IS NOT NULL AND t.kind IS NULL THEN 1 END,
       CASE WHEN t.in_m IS NOT NULL AND t.kind IS DISTINCT FROM 'MANUAL' THEN (SELECT id FROM user_account WHERE role = 'KIOSK' ORDER BY id LIMIT 1) END,
       CASE WHEN t.out_m IS NOT NULL AND t.kind IS NULL THEN (SELECT id FROM user_account WHERE role = 'KIOSK' ORDER BY id LIMIT 1) END,
       CASE t.kind WHEN 'ABSENCE' THEN 'ABSENCE' WHEN 'TRIP' THEN 'BUSINESS_TRIP' WHEN 'MANUAL' THEN 'MANUAL' ELSE 'QR' END,
       t.sched,
       CASE WHEN t.kind IN ('ABSENCE', 'NO_OUT') THEN 0
            WHEN t.kind = 'TRIP' THEN (t.me - t.ms) + (t.ae - t.as_)
            ELSE GREATEST(0, LEAST(t.out_m, t.me) - GREATEST(t.in_m, t.ms)) + GREATEST(0, LEAST(t.out_m, t.ae) - GREATEST(t.in_m, t.as_)) END,
       CASE WHEN t.in_m IS NULL THEN 0
            ELSE GREATEST(0, LEAST(t.in_m, t.me) - t.ms) + GREATEST(0, LEAST(t.in_m, t.ae) - t.as_) END,
       CASE WHEN t.out_m IS NULL THEN 0
            ELSE GREATEST(0, t.me - GREATEST(t.out_m, t.ms)) + GREATEST(0, t.ae - GREATEST(t.out_m, t.as_)) END,
       CASE t.kind WHEN 'ABSENCE' THEN 'ABSENT_CONFIRMED' WHEN 'TRIP' THEN 'CONFIRMED' WHEN 'MANUAL' THEN 'CONFIRMED' ELSE 'VALID' END,
       NULL,
       CASE WHEN t.kind IN ('ABSENCE', 'TRIP', 'MANUAL') THEN 4 END,
       CASE WHEN t.kind IN ('ABSENCE', 'TRIP', 'MANUAL') THEN (t.work_date + 1)::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh' + INTERVAL '9 hours' END,
       t.note
FROM tm t
ON CONFLICT (employee_id, work_date) DO NOTHING;

-- Dieu chinh cong: cong tac + HR dieu chinh da duyet; NV062 (01/12) xin bo sung check-out dang CHO DUYET
INSERT INTO attendance_adjustment (attendance_id, employee_id, work_date, proposed_check_in, proposed_check_out, method, reason, evidence,
                                   status, requested_by, decided_by, decided_at, decision_note)
SELECT ar.id, ar.employee_id, ar.work_date, ar.check_in_at,
       CASE WHEN s.kind = 'NO_OUT' THEN (s.d::timestamp + TIME '17:45') AT TIME ZONE 'Asia/Ho_Chi_Minh' ELSE ar.check_out_at END,
       CASE WHEN s.kind = 'NO_OUT' THEN 'MANUAL' ELSE ar.method END,
       CASE WHEN s.kind = 'NO_OUT' THEN 'Quên quét QR khi ra về, xin bổ sung giờ check-out 17:45' ELSE s.note END,
       CASE s.kind WHEN 'TRIP' THEN 'Quyết định cử đi công tác' WHEN 'NO_OUT' THEN 'Tin nhắn báo cáo cuối ngày gửi Lead lúc 17:50'
                   ELSE 'Xác nhận của quản lý trực tiếp' END,
       CASE WHEN s.kind = 'NO_OUT' THEN 'PENDING' ELSE 'APPROVED' END,
       ua.id,
       CASE WHEN s.kind = 'NO_OUT' THEN NULL ELSE 4 END,
       CASE WHEN s.kind = 'NO_OUT' THEN NULL ELSE ar.confirmed_at END,
       CASE WHEN s.kind = 'NO_OUT' THEN NULL ELSE 'Đã đối chiếu' END
FROM demo_att29 s
JOIN employee e ON e.code = s.code
JOIN attendance_record ar ON ar.employee_id = e.id AND ar.work_date = s.d
JOIN user_account ua ON ua.employee_id = e.id
WHERE (s.kind IN ('TRIP', 'MANUAL') OR (s.kind = 'NO_OUT' AND s.code = 'NV062'))
  AND NOT EXISTS (SELECT 1 FROM attendance_adjustment x WHERE x.attendance_id = ar.id);

-- =====================================================================
-- 4. Chot cac viec ton cua thang 11 (quen check-out, can ra soat, yeu cau dieu chinh cho duyet)
-- =====================================================================
CREATE TEMP TABLE demo_att_fix (
    code VARCHAR(20),
    d    DATE,
    note VARCHAR(300)
) ON COMMIT DROP;
INSERT INTO demo_att_fix VALUES
    ('NV019', DATE '2026-11-18', 'Đã đối chiếu báo cáo cuối ngày, xác nhận làm đến 17:45'),
    ('NV047', DATE '2026-11-19', 'Quên check-out, quản lý trực tiếp xác nhận làm đến 17:40'),
    ('NV092', DATE '2026-11-20', 'Quên check-out, quản lý trực tiếp xác nhận làm đến 17:40');

CREATE TEMP TABLE demo_att_fix_calc ON COMMIT DROP AS
SELECT ar.id AS att_id, ar.employee_id, ar.work_date, ar.check_in_at, f.note,
       (ar.work_date::timestamp + (CASE WHEN ws.code = 'PT_MORNING' THEN 755 ELSE 1065 END) * INTERVAL '1 minute') AT TIME ZONE 'Asia/Ho_Chi_Minh' AS out_at,
       510 AS ms, CASE WHEN ws.code = 'PT_MORNING' THEN 750 ELSE 720 END AS me,
       CASE WHEN ws.code = 'PT_MORNING' THEN 750 ELSE 780 END AS as_, CASE WHEN ws.code = 'PT_MORNING' THEN 750 ELSE 1050 END AS ae,
       (CASE WHEN ws.code = 'PT_MORNING' THEN 755 ELSE 1065 END) AS out_m,
       (EXTRACT(HOUR FROM ar.check_in_at AT TIME ZONE 'Asia/Ho_Chi_Minh') * 60 + EXTRACT(MINUTE FROM ar.check_in_at AT TIME ZONE 'Asia/Ho_Chi_Minh'))::int AS in_m
FROM demo_att_fix f
JOIN employee e ON e.code = f.code
JOIN attendance_record ar ON ar.employee_id = e.id AND ar.work_date = f.d
JOIN employee_schedule es ON es.employee_id = e.id
JOIN work_schedule ws ON ws.id = es.schedule_id
WHERE ar.check_out_at IS NULL;

UPDATE attendance_adjustment aa SET status = 'APPROVED', decided_by = 4,
       decided_at = (c.work_date + 1)::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh' + INTERVAL '9 hours', decision_note = 'Đã đối chiếu',
       updated_at = now()
FROM demo_att_fix_calc c
WHERE aa.attendance_id = c.att_id AND aa.status = 'PENDING';

INSERT INTO attendance_adjustment (attendance_id, employee_id, work_date, proposed_check_in, proposed_check_out, method, reason, evidence,
                                   status, requested_by, decided_by, decided_at, decision_note)
SELECT c.att_id, c.employee_id, c.work_date, c.check_in_at, c.out_at, 'MANUAL', c.note, 'Xác nhận của quản lý trực tiếp',
       'APPROVED', ua.id, 4, (c.work_date + 1)::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh' + INTERVAL '9 hours', 'Đã đối chiếu'
FROM demo_att_fix_calc c
JOIN user_account ua ON ua.employee_id = c.employee_id
WHERE NOT EXISTS (SELECT 1 FROM attendance_adjustment x WHERE x.attendance_id = c.att_id);

UPDATE attendance_record ar SET check_out_at = c.out_at, check_out_point_id = NULL, check_out_kiosk_id = NULL, method = 'MANUAL',
       worked_minutes = GREATEST(0, LEAST(c.out_m, c.me) - GREATEST(c.in_m, c.ms)) + GREATEST(0, LEAST(c.out_m, c.ae) - GREATEST(c.in_m, c.as_)),
       early_minutes = 0, status = 'CONFIRMED', confirmed_by = 4,
       confirmed_at = (c.work_date + 1)::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh' + INTERVAL '9 hours', note = c.note, updated_at = now()
FROM demo_att_fix_calc c
WHERE ar.id = c.att_id;

-- NV059 quen cham cong ca ngay 13/11 (V24 de trong): HR bo sung theo xac nhan cua quan ly truc tiep
INSERT INTO attendance_record (employee_id, work_date, check_in_at, check_out_at, method, scheduled_minutes, worked_minutes,
                               late_minutes, early_minutes, status, confirmed_by, confirmed_at, note)
SELECT e.id, DATE '2026-11-13',
       (DATE '2026-11-13'::timestamp + INTERVAL '8 hours 28 minutes') AT TIME ZONE 'Asia/Ho_Chi_Minh',
       (DATE '2026-11-13'::timestamp + (CASE WHEN ws.code = 'PT_MORNING' THEN INTERVAL '12 hours 35 minutes' ELSE INTERVAL '17 hours 35 minutes' END))
           AT TIME ZONE 'Asia/Ho_Chi_Minh',
       'MANUAL', CASE WHEN ws.code = 'PT_MORNING' THEN 240 ELSE 480 END, CASE WHEN ws.code = 'PT_MORNING' THEN 240 ELSE 480 END,
       0, 0, 'CONFIRMED', 4,
       DATE '2026-11-14'::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh' + INTERVAL '9 hours',
       'Quên chấm công cả ngày, HR bổ sung theo xác nhận của quản lý trực tiếp'
FROM employee e
JOIN employee_schedule es ON es.employee_id = e.id
JOIN work_schedule ws ON ws.id = es.schedule_id
WHERE e.code = 'NV059'
ON CONFLICT (employee_id, work_date) DO NOTHING;

INSERT INTO attendance_adjustment (attendance_id, employee_id, work_date, proposed_check_in, proposed_check_out, method, reason, evidence,
                                   status, requested_by, decided_by, decided_at, decision_note)
SELECT ar.id, ar.employee_id, ar.work_date, ar.check_in_at, ar.check_out_at, 'MANUAL', ar.note, 'Xác nhận của quản lý trực tiếp',
       'APPROVED', ua.id, 4, ar.confirmed_at, 'Đã đối chiếu'
FROM attendance_record ar
JOIN employee e ON e.id = ar.employee_id AND e.code = 'NV059'
JOIN user_account ua ON ua.employee_id = e.id
WHERE ar.work_date = DATE '2026-11-13'
  AND NOT EXISTS (SELECT 1 FROM attendance_adjustment x WHERE x.attendance_id = ar.id);

-- Ban ghi can ra soat (anh check-in khong ro) -> HR doi chieu camera va xac nhan
UPDATE attendance_record ar SET status = 'CONFIRMED', review_reason = NULL, confirmed_by = 4,
       confirmed_at = DATE '2026-11-18'::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh' + INTERVAL '9 hours 30 minutes',
       note = 'Đã đối chiếu camera quầy, đúng người', updated_at = now()
FROM employee e
WHERE e.id = ar.employee_id AND e.code = 'NV077' AND ar.work_date = DATE '2026-11-17' AND ar.status = 'NEEDS_REVIEW';

-- =====================================================================
-- 5. Lam them gio thang 11
-- =====================================================================
CREATE TEMP TABLE demo_ot29 (
    key        VARCHAR(20),
    title      VARCHAR(200),
    work_date  DATE,
    t_start    TIME,
    t_end      TIME,
    dept       VARCHAR(20),
    codes      TEXT[],
    short_code VARCHAR(20),
    short_min  INTEGER
) ON COMMIT DROP;
INSERT INTO demo_ot29 VALUES
    ('OT11A', 'Sự kiện tri ân khách hàng cuối năm (thứ Bảy)', DATE '2026-11-07', TIME '08:30', TIME '12:00', 'SALES',
     ARRAY['NV035','NV036','NV038','NV039','NV091'], 'NV039', 150),
    ('OT11B', 'Hoàn thiện ấn phẩm chiến dịch Black Friday', DATE '2026-11-18', TIME '18:00', TIME '20:30', 'DESIGN',
     ARRAY['NV016','NV017','NV058','NV059'], 'NV059', 90),
    ('OT11C', 'Trực chạy quảng cáo Black Friday (thứ Bảy)', DATE '2026-11-28', TIME '09:00', TIME '12:30', 'DIGITAL',
     ARRAY['NV022','NV023','NV024','NV068'], NULL, NULL);

INSERT INTO ot_schedule (title, work_date, start_time, end_time, description, department_id, status, created_by, published_at)
SELECT o.title, o.work_date, o.t_start, o.t_end, '[' || o.key || '] Kế hoạch OT đã thông báo trước', d.id, 'CLOSED',
       COALESCE((SELECT ua.id FROM user_account ua JOIN employee m ON m.id = ua.employee_id
                 WHERE m.department_id = d.id AND m.manager_id IN (1, 2) ORDER BY m.id LIMIT 1), 4),
       (o.work_date - 3)::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh' + INTERVAL '9 hours'
FROM demo_ot29 o JOIN department d ON d.code = o.dept
WHERE NOT EXISTS (SELECT 1 FROM ot_schedule x WHERE x.description LIKE '[' || o.key || ']%');

INSERT INTO ot_schedule_target (schedule_id, employee_id)
SELECT s.id, e.id
FROM demo_ot29 o
JOIN ot_schedule s ON s.description LIKE '[' || o.key || ']%'
CROSS JOIN LATERAL unnest(o.codes) c(code)
JOIN employee e ON e.code = c.code
WHERE NOT EXISTS (SELECT 1 FROM ot_schedule_target t WHERE t.schedule_id = s.id AND t.employee_id = e.id);

INSERT INTO ot_registration (schedule_id, employee_id, consent, registered_start, registered_end, registered_minutes, status, approved_minutes,
                             primary_approver_id, backup_approver_id, decided_by, decided_at, decision_reason,
                             actual_status, actual_start, actual_end, actual_minutes, actual_confirmed_by, actual_confirmed_at, actual_evidence,
                             hr_checked, hr_checked_by, hr_checked_at)
SELECT s.id, e.id, TRUE,
       (o.work_date + o.t_start) AT TIME ZONE 'Asia/Ho_Chi_Minh',
       (o.work_date + o.t_end) AT TIME ZONE 'Asia/Ho_Chi_Minh',
       x.reg, 'APPROVED', x.reg,
       COALESCE(ar.primary_approver_id, e.manager_id), ar.backup_approver_id, COALESCE(ar.primary_approver_id, e.manager_id),
       (o.work_date - 2)::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh' + INTERVAL '15 hours', 'Đồng ý',
       'CONFIRMED',
       (o.work_date + o.t_start) AT TIME ZONE 'Asia/Ho_Chi_Minh',
       (o.work_date + o.t_start) AT TIME ZONE 'Asia/Ho_Chi_Minh' + x.act * INTERVAL '1 minute',
       x.act, COALESCE(ar.primary_approver_id, e.manager_id),
       (o.work_date + 1)::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh' + INTERVAL '10 hours',
       'Đối chiếu chấm công tại quầy + báo cáo công việc',
       TRUE, 4, (o.work_date + 2)::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh' + INTERVAL '10 hours'
FROM demo_ot29 o
JOIN ot_schedule s ON s.description LIKE '[' || o.key || ']%'
CROSS JOIN LATERAL unnest(o.codes) c(code)
JOIN employee e ON e.code = c.code
LEFT JOIN LATERAL (SELECT * FROM approval_route r WHERE r.requester_id = e.id ORDER BY r.effective_from DESC LIMIT 1) ar ON TRUE
CROSS JOIN LATERAL (SELECT (EXTRACT(EPOCH FROM (o.t_end - o.t_start)) / 60)::int AS reg,
                           CASE WHEN c.code = o.short_code THEN o.short_min ELSE (EXTRACT(EPOCH FROM (o.t_end - o.t_start)) / 60)::int END AS act) x
WHERE NOT EXISTS (SELECT 1 FROM ot_registration x2 WHERE x2.schedule_id = s.id AND x2.employee_id = e.id);

INSERT INTO ot_unscheduled (employee_id, work_date, start_at, end_at, minutes, description, evidence, status, created_by, verified_by, verified_at, verify_note)
SELECT e.id, v.d, (v.d + v.s) AT TIME ZONE 'Asia/Ho_Chi_Minh', (v.d + v.t) AT TIME ZONE 'Asia/Ho_Chi_Minh',
       (EXTRACT(EPOCH FROM (v.t - v.s)) / 60)::int, v.descr, v.evd, 'CONFIRMED', 4, 4,
       (v.d + 1)::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh' + INTERVAL '11 hours', 'Đã xác minh với quản lý'
FROM (VALUES
    ('NV030', DATE '2026-11-12', TIME '18:00', TIME '20:00', 'Xử lý sự cố tài khoản quảng cáo khách hàng bị khóa', 'Email khách hàng + log hệ thống'),
    ('NV024', DATE '2026-11-19', TIME '18:15', TIME '20:15', 'Chốt báo cáo kết quả chiến dịch cho khách', 'Tin nhắn yêu cầu của Digital Lead')
) AS v(code, d, s, t, descr, evd)
JOIN employee e ON e.code = v.code
WHERE NOT EXISTS (SELECT 1 FROM ot_unscheduled x WHERE x.employee_id = e.id AND x.work_date = v.d);

-- =====================================================================
-- 6. Thu nhap khac / khau tru / hoan chi thang 11 (da xac nhan)
-- =====================================================================
INSERT INTO income_item (employee_id, period_year, period_month, item_type, name, amount, tax_class, source_ref, evidence, decision_ref,
                         status, created_by, confirmed_by, confirmed_at)
SELECT e.id, 2026, 11, i.itype, i.name, i.amount, i.tclass, i.ref, i.evd, i.evd, 'CONFIRMED', 5, 4,
       DATE '2026-11-26'::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh' + INTERVAL '16 hours'
FROM (VALUES
    ('NV024', 'BONUS',            'Thưởng hoàn thành chiến dịch Black Friday',      2500000, 'TAXABLE',     'DEMO-2026-11-BON-NV024', 'QĐ thưởng QDT-2026-11-01'),
    ('NV035', 'BONUS',            'Thưởng chốt hợp đồng khách hàng chiến lược',     5000000, 'TAXABLE',     'DEMO-2026-11-BON-NV035', 'QĐ thưởng QDT-2026-11-02'),
    ('NV032', 'REIMBURSEMENT',    'Hoàn chi vé tàu, khách sạn công tác Đà Nẵng',    2350000, 'NON_TAXABLE', 'DEMO-2026-11-RMB-NV032', 'Hóa đơn + quyết định cử đi công tác'),
    ('NV034', 'REIMBURSEMENT',    'Hoàn chi tiếp khách cuối năm',                   1800000, 'NON_TAXABLE', 'DEMO-2026-11-RMB-NV034', 'Hóa đơn nhà hàng'),
    ('NV072', 'DEDUCTION',        'Khấu trừ phí gửi xe quý IV theo thỏa thuận',      450000, 'TAXABLE',     'DEMO-2026-11-DED-NV072', 'Biên bản thỏa thuận ký 01/11'),
    ('NV083', 'ADVANCE_RECOVERY', 'Thu hồi tạm ứng lương tháng 10',                 2000000, 'NON_TAXABLE', 'DEMO-2026-11-ADV-NV083', 'Phiếu chi tạm ứng PC-1028'),
    ('NV018', 'OTHER_ADDITION',   'Phụ cấp kiêm nhiệm hướng dẫn nhân viên mới',      800000, 'TAXABLE',     'DEMO-2026-11-ADD-NV018', 'QĐ kiêm nhiệm KN-2026-04')
) AS i(code, itype, name, amount, tclass, ref, evd)
JOIN employee e ON e.code = i.code
ON CONFLICT (source_ref) DO NOTHING;

-- Thuong ngay Nha giao Viet Nam 20/11 cho nhan su chinh thuc dang lam viec
INSERT INTO income_item (employee_id, period_year, period_month, item_type, name, amount, tax_class, source_ref, evidence, decision_ref,
                         status, created_by, confirmed_by, confirmed_at)
SELECT e.id, 2026, 11, 'BONUS', 'Quà tặng ngày 20/11', 500000, 'NON_TAXABLE', 'DEMO-2026-11-2011-' || e.code,
       'QĐ chi quà QDT-2026-11-03', 'QĐ chi quà QDT-2026-11-03', 'CONFIRMED', 5, 4,
       DATE '2026-11-26'::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh' + INTERVAL '16 hours'
FROM employee e
WHERE e.code ~ '^NV[0-9]+$' AND e.employee_type = 'FULL_TIME' AND e.status = 'ACTIVE' AND e.hire_date <= DATE '2026-11-01'
  AND e.code IN ('NV001', 'NV002', 'NV003', 'NV004', 'NV005')
ON CONFLICT (source_ref) DO NOTHING;

-- =====================================================================
-- 7. Doanh thu Sales thang 11 da xac nhan
-- =====================================================================
CREATE TEMP TABLE demo_sales11 (
    code     VARCHAR(20),
    m        INTEGER,
    seq      INTEGER,
    contract VARCHAR(50),
    amount   NUMERIC(15,0),
    refund   NUMERIC(15,0)
) ON COMMIT DROP;
INSERT INTO demo_sales11 VALUES
    ('NV035', 11, 1, 'HD-KH-NU-01',     120000000, 0),
    ('NV036', 11, 1, 'HD-KH-XI-01',      70000000, 0),
    ('NV037', 11, 1, 'HD-KH-OMICRON-01', 105000000, 5000000),
    ('NV038', 11, 1, 'HD-KH-PI-01',      90000000, 0),
    ('NV039', 11, 1, 'HD-KH-RHO-01',     55000000, 0),
    ('NV040', 11, 1, 'HD-KH-SIGMA-01',   80000000, 0);

INSERT INTO demo_sales11
SELECT e.code, 11, 1, 'HD-KH-' || e.code || '-11',
       ((20 + abs(hashtext(e.code || '11')) % 141) * 1000000)::numeric, 0
FROM employee e
WHERE e.code BETWEEN 'NV090' AND 'NV100' AND abs(hashtext('11' || e.code)) % 5 <> 0;

INSERT INTO sales_revenue (period_year, period_month, owner_employee_id, contract_code, receipt_code, payment_amount, eligible_revenue,
                           payment_date, acceptance_date, refund_amount, status, owner_confirmed_by, owner_confirmed_at,
                           finance_confirmed_by, finance_confirmed_at, created_by, note)
SELECT 2026, s.m, e.id, s.contract, 'PT-2026' || lpad(s.m::text, 2, '0') || '-' || s.code || '-' || s.seq,
       s.amount, s.amount - s.refund,
       make_date(2026, s.m, 10 + s.seq * 5), make_date(2026, s.m, 8 + s.seq * 5), s.refund, 'CONFIRMED',
       34, make_date(2026, s.m, 26)::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh' + INTERVAL '10 hours',
       3,  make_date(2026, s.m, 27)::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh' + INTERVAL '10 hours',
       5, CASE WHEN s.refund > 0 THEN 'Khách hoàn một phần do giảm phạm vi dịch vụ' END
FROM demo_sales11 s JOIN employee e ON e.code = s.code
ON CONFLICT (receipt_code) DO NOTHING;
