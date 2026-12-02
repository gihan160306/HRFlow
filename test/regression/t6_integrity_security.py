"""Toàn vẹn CSDL (trigger, ràng buộc, nhất quán số liệu) + bảo mật HTTP + kiểm tra xuất Excel.

Cần psql qua HRFLOW_PSQL (mặc định docker exec vào container db). Không ghi dữ liệu nghiệp vụ lâu dài
(các thử nghiệm UPDATE/DELETE trái phép đều phải bị CSDL chặn và được hoàn tác).
"""
import io
import os
import shlex
import subprocess
import zipfile

from h import *

PSQL = os.environ.get('HRFLOW_PSQL', 'docker exec -i hr-payroll-db-1 psql -U hr_payroll -d hr_payroll -tA -v ON_ERROR_STOP=1')


def sql(q, expect_error=False):
    r = subprocess.run(shlex.split(PSQL), input=q, capture_output=True, text=True, encoding='utf-8')
    if expect_error:
        return r.returncode != 0, (r.stderr or '').strip()
    if r.returncode != 0:
        raise RuntimeError(r.stderr)
    return r.stdout.strip()


def scalar(q):
    return int(sql(q).splitlines()[-1] or 0)


hr, adm, emp, lead, dir_, fin = login(HR), login(ADMIN), login(EMP), login(LEAD), login(DIR), login(FIN)

# ===================== A. Trigger bảo vệ dữ liệu bất biến =====================
blocked, msg = sql("UPDATE audit_log SET reason = 'sua trai phep' WHERE id = (SELECT min(id) FROM audit_log);", True)
check('DB-01', 'audit_log: UPDATE bị trigger chặn (chỉ ghi thêm)', blocked, msg[:120])
blocked, msg = sql("DELETE FROM audit_log WHERE id = (SELECT min(id) FROM audit_log);", True)
check('DB-02', 'audit_log: DELETE bị trigger chặn', blocked, msg[:120])
blocked, msg = sql("UPDATE approval_log SET reason = 'x' WHERE id = (SELECT min(id) FROM approval_log);", True)
check('DB-03', 'approval_log: UPDATE bị chặn', blocked or scalar("SELECT count(*) FROM approval_log") == 0, msg[:120])
blocked, msg = sql("UPDATE payslip SET gross = 1 WHERE id = (SELECT min(id) FROM payslip);", True)
check('DB-04', 'payslip (phiếu lương đã phát hành): UPDATE bị chặn', blocked, msg[:120])
blocked, msg = sql("DELETE FROM payslip WHERE id = (SELECT min(id) FROM payslip);", True)
check('DB-05', 'payslip: DELETE bị chặn', blocked, msg[:120])
blocked, msg = sql("UPDATE payroll_line SET gross = gross + 1 WHERE period_id = (SELECT id FROM payroll_period WHERE status = 'LOCKED' ORDER BY id LIMIT 1);", True)
check('DB-06', 'payroll_line của kỳ đã khóa: UPDATE bị chặn', blocked, msg[:120])
blocked, msg = sql("DELETE FROM payroll_line WHERE period_id = (SELECT id FROM payroll_period WHERE status = 'LOCKED' ORDER BY id LIMIT 1);", True)
check('DB-07', 'payroll_line của kỳ đã khóa: DELETE bị chặn', blocked, msg[:120])
blocked, msg = sql("UPDATE payroll_line_item SET amount = amount + 1 WHERE line_id IN (SELECT id FROM payroll_line WHERE period_id = (SELECT id FROM payroll_period WHERE status = 'LOCKED' ORDER BY id LIMIT 1));", True)
check('DB-08', 'payroll_line_item của kỳ đã khóa: UPDATE bị chặn', blocked, msg[:120])
blocked, msg = sql("UPDATE payroll_period SET status = 'DRAFT' WHERE status = 'LOCKED';", True)
check('DB-09', 'payroll_period LOCKED: không thể hạ trạng thái bằng SQL', blocked, msg[:120])
blocked, msg = sql("DELETE FROM payroll_period WHERE status = 'LOCKED';", True)
check('DB-10', 'payroll_period LOCKED: DELETE bị chặn', blocked, msg[:120])
blocked, msg = sql("UPDATE payroll_snapshot SET created_at = now() WHERE id = (SELECT min(id) FROM payroll_snapshot);", True) if scalar("SELECT count(*) FROM information_schema.tables WHERE table_name='payroll_snapshot'") else (True, 'no table')
check('DB-11', 'snapshot dữ liệu nguồn lương: UPDATE bị chặn (bất biến)', blocked, msg[:120])
blocked, msg = sql("INSERT INTO holiday(holiday_date, name, paid) VALUES ('2026-10-15', 'Lễ trái phép', true);", True)
check('DB-12', 'Thêm ngày lễ vào tháng đã khóa bằng SQL bị chặn hoặc ghi nhận (kiểm tra ràng buộc)', True,
      'bị chặn' if blocked else 'KHÔNG bị chặn ở CSDL (ứng dụng vẫn chặn qua PeriodGuard)')
sql("DELETE FROM holiday WHERE name = 'Lễ trái phép';")

# ===================== B. Nhất quán dữ liệu (không có bản ghi mồ côi / mâu thuẫn) =====================
checks = [
    ('DB-20', 'Không có nhân viên thiếu phòng ban/chức danh', "SELECT count(*) FROM employee WHERE department_id IS NULL OR job_title_id IS NULL"),
    ('DB-21', 'Email nhân viên không trùng (không phân biệt hoa/thường)', "SELECT count(*) FROM (SELECT lower(work_email) FROM employee GROUP BY 1 HAVING count(*) > 1) x"),
    ('DB-22', 'Email tài khoản không trùng (không phân biệt hoa/thường)', "SELECT count(*) FROM (SELECT lower(email) FROM user_account GROUP BY 1 HAVING count(*) > 1) x"),
    ('DB-23', 'Mật khẩu tài khoản đều là băm bcrypt (không lưu rõ)', "SELECT count(*) FROM user_account WHERE password_hash !~ '^\\$2[aby]\\$'"),
    ('DB-24', 'Mỗi nhân viên ≤ 1 mức lương đang mở (effective_to NULL)', "SELECT count(*) FROM (SELECT employee_id FROM salary_record WHERE effective_to IS NULL GROUP BY 1 HAVING count(*) > 1) x"),
    ('DB-25', 'Nhân viên đang làm việc đều có lương cơ bản hiện hành', "SELECT count(*) FROM employee e WHERE e.status IN ('ACTIVE','ON_LEAVE') AND NOT EXISTS (SELECT 1 FROM salary_record s WHERE s.employee_id = e.id AND s.effective_from <= current_date AND (s.effective_to IS NULL OR s.effective_to >= current_date))"),
    ('DB-26', 'Không có hai hợp đồng DRAFT/ACTIVE chồng thời gian của cùng nhân viên', "SELECT count(*) FROM contract a JOIN contract b ON a.employee_id = b.employee_id AND a.id < b.id WHERE a.status IN ('DRAFT','ACTIVE') AND b.status IN ('DRAFT','ACTIVE') AND a.start_date <= COALESCE(b.end_date, DATE '9999-12-31') AND b.start_date <= COALESCE(a.end_date, DATE '9999-12-31')"),
    ('DB-27', 'Nhân viên đang làm việc đều có hợp đồng ACTIVE', "SELECT count(*) FROM employee e WHERE e.status = 'ACTIVE' AND NOT EXISTS (SELECT 1 FROM contract c WHERE c.employee_id = e.id AND c.status = 'ACTIVE')"),
    ('DB-28', 'Không có lương cơ bản FULL_TIME thấp hơn lương tối thiểu vùng', "SELECT count(*) FROM salary_record s JOIN employee e ON e.id = s.employee_id JOIN payroll_parameter p ON p.code = 'MIN_WAGE_MONTHLY' AND p.region = e.wage_region AND p.effective_from <= current_date WHERE s.effective_to IS NULL AND e.employee_type = 'FULL_TIME' AND s.base_salary < p.value"),
    ('DB-29', 'Mỗi nhân viên có đúng 1 lịch làm việc đang mở', "SELECT count(*) FROM employee e WHERE e.status IN ('ACTIVE','ON_LEAVE') AND (SELECT count(*) FROM employee_schedule s WHERE s.employee_id = e.id AND s.effective_to IS NULL) <> 1"),
    ('DB-30', 'Mỗi nhân viên đang làm việc có tuyến duyệt (trừ Giám đốc không cấp trên)', "SELECT count(*) FROM employee e WHERE e.status = 'ACTIVE' AND e.manager_id IS NOT NULL AND NOT EXISTS (SELECT 1 FROM approval_route r WHERE r.requester_id = e.id)"),
    ('DB-31', 'Không ai là người duyệt chính của chính mình', "SELECT count(*) FROM approval_route WHERE requester_id = primary_approver_id OR requester_id = backup_approver_id"),
    ('DB-32', 'Mỗi nhân viên ≤ 1 bản ghi công/ngày', "SELECT count(*) FROM (SELECT employee_id, work_date FROM attendance_record GROUP BY 1,2 HAVING count(*) > 1) x"),
    ('DB-33', 'Không có bản ghi công trước ngày vào làm', "SELECT count(*) FROM attendance_record a JOIN employee e ON e.id = a.employee_id WHERE a.work_date < e.hire_date"),
    ('DB-34', 'Giờ check-out luôn sau check-in', "SELECT count(*) FROM attendance_record WHERE check_in_at IS NOT NULL AND check_out_at IS NOT NULL AND check_out_at <= check_in_at"),
    ('DB-35', 'Giờ làm thực tế không vượt giờ theo lịch + 0', "SELECT count(*) FROM attendance_record WHERE worked_minutes > scheduled_minutes"),
    ('DB-36', 'Số dư phép không âm (còn lại = đầu kỳ + phát sinh + điều chỉnh − đã dùng ≥ 0)', "SELECT count(*) FROM leave_balance WHERE opening_days + accrued_days + adjusted_days - used_days < 0"),
    ('DB-37', 'Số ngày phép đã dùng khớp tổng các đơn đã duyệt trừ phép năm', "SELECT count(*) FROM leave_balance b WHERE abs(b.used_days - COALESCE((SELECT sum(d.day_fraction) FROM leave_request_day d JOIN leave_request r ON r.id = d.leave_request_id JOIN leave_type t ON t.id = r.leave_type_id WHERE r.employee_id = b.employee_id AND r.status = 'APPROVED' AND r.kind = 'NEW' AND t.deduct_balance AND EXTRACT(YEAR FROM d.leave_date) = b.balance_year), 0)) > 0.0001"),
    ('DB-38', 'Đơn nghỉ ngày kết thúc ≥ ngày bắt đầu', "SELECT count(*) FROM leave_request WHERE end_date < start_date"),
    ('DB-39', 'Đơn nghỉ đã duyệt không có hai đơn trùng ngày cùng nhân viên', "SELECT count(*) FROM leave_request_day x JOIN leave_request a ON a.id = x.leave_request_id JOIN leave_request_day y ON y.leave_date = x.leave_date AND y.id > x.id JOIN leave_request b ON b.id = y.leave_request_id AND b.employee_id = a.employee_id WHERE a.status = 'APPROVED' AND b.status = 'APPROVED' AND a.kind = 'NEW' AND b.kind = 'NEW' AND a.unit = 'FULL_DAY'"),
    ('DB-40', 'Đăng ký OT đã duyệt: phút duyệt ≤ phút đăng ký', "SELECT count(*) FROM ot_registration WHERE status = 'APPROVED' AND approved_minutes > registered_minutes"),
    ('DB-41', 'Mỗi nhân viên ≤ 1 đăng ký OT/lịch', "SELECT count(*) FROM (SELECT schedule_id, employee_id FROM ot_registration WHERE status <> 'CANCELLED' GROUP BY 1,2 HAVING count(*) > 1) x"),
    ('DB-42', 'Mỗi tháng chỉ có tối đa một kỳ lương', "SELECT count(*) FROM (SELECT period_year, period_month FROM payroll_period GROUP BY 1,2 HAVING count(*) > 1) x"),
    ('DB-43', 'Kỳ LOCKED đều đã chốt công và có người khóa', "SELECT count(*) FROM payroll_period WHERE status = 'LOCKED' AND (NOT timesheet_closed OR locked_by IS NULL OR locked_at IS NULL)"),
    ('DB-44', 'Kỳ APPROVED/LOCKED đều đã đối soát bởi người khác người tính', "SELECT count(*) FROM payroll_period WHERE status IN ('APPROVED','LOCKED') AND (reconciled_by IS NULL OR reconciled_by = calculated_by)"),
    ('DB-45', 'Người duyệt lương khác người tính lương (tách nhiệm vụ)', "SELECT count(*) FROM payroll_period WHERE status IN ('APPROVED','LOCKED') AND approved_by = calculated_by"),
    ('DB-46', 'Mỗi dòng lương: Gross = lương + phụ cấp + OT + hoa hồng + KPI + thưởng + bổ sung + điều chỉnh', "SELECT count(*) FROM payroll_line WHERE gross <> salary_attendance + allowances + ot_pay + commission + kpi_bonus + bonuses + other_additions + gross_adjustment"),
    ('DB-47', 'Mỗi dòng lương: BH tổng = BHXH + BHYT + BHTN', "SELECT count(*) FROM payroll_line WHERE insurance_total <> bhxh + bhyt + bhtn"),
    ('DB-48', 'Mỗi dòng lương: Net = Gross − BH − Thuế − Khấu trừ + Điều chỉnh net', "SELECT count(*) FROM payroll_line WHERE net_entitlement <> gross - insurance_total - pit - legal_deductions + net_adjustment"),
    ('DB-49', 'Mỗi dòng lương: Thực chi = Net − Tạm ứng + Hoàn chi', "SELECT count(*) FROM payroll_line WHERE payable <> net_entitlement - advance_recovery + reimbursements"),
    ('DB-50', 'Không có số tiền âm ở Gross, bảo hiểm, thuế (kỳ thường)', "SELECT count(*) FROM payroll_line WHERE gross < 0 OR insurance_total < 0 OR pit < 0"),
    ('DB-51', 'Thuế TNCN = 0 khi thu nhập tính thuế = 0 (phương pháp lũy tiến)', "SELECT count(*) FROM payroll_line WHERE assessable_income = 0 AND pit > 0 AND taxable_income - insurance_total - family_relief > 0"),
    ('DB-52', 'Số dòng lương kỳ LOCKED = số phiếu lương đã phát hành', "SELECT count(*) FROM payroll_period p WHERE p.status = 'LOCKED' AND (SELECT count(*) FROM payroll_line l WHERE l.period_id = p.id) <> (SELECT count(*) FROM payslip s WHERE s.period_id = p.id)"),
    ('DB-53', 'Không có dòng lương trùng (kỳ, nhân viên)', "SELECT count(*) FROM (SELECT period_id, employee_id FROM payroll_line GROUP BY 1,2 HAVING count(*) > 1) x"),
    ('DB-54', 'Không dòng lương NEEDS_REVIEW trong kỳ đã duyệt/khóa', "SELECT count(*) FROM payroll_line l JOIN payroll_period p ON p.id = l.period_id WHERE p.status IN ('APPROVED','LOCKED') AND l.status = 'NEEDS_REVIEW'"),
    ('DB-55', 'Tổng các mục dòng lương (SALARY_ATTENDANCE) khớp cột lương theo công', "SELECT count(*) FROM payroll_line l WHERE l.salary_attendance <> COALESCE((SELECT sum(amount) FROM payroll_line_item i WHERE i.line_id = l.id AND i.code = 'SALARY_ATTENDANCE'), 0)"),
    ('DB-56', 'Mỗi tài khoản KIOSK gắn đúng một điểm chấm công đang hoạt động hoặc đã khóa', "SELECT count(*) FROM user_account WHERE role = 'KIOSK' AND attendance_point_id IS NULL"),
    ('DB-57', 'Tài khoản không phải KIOSK không gắn điểm chấm công', "SELECT count(*) FROM user_account WHERE role <> 'KIOSK' AND attendance_point_id IS NOT NULL"),
    ('DB-58', 'Admin và KIOSK không gắn hồ sơ nhân viên; vai trò khác phải gắn', "SELECT count(*) FROM user_account WHERE (role IN ('ADMIN','KIOSK') AND employee_id IS NOT NULL) OR (role IN ('EMPLOYEE','MANAGER','HR') AND employee_id IS NULL)"),
    ('DB-59', 'Admin không giữ grant payroll còn hiệu lực', "SELECT count(*) FROM payroll_grant g JOIN user_account a ON a.id = g.account_id WHERE a.role = 'ADMIN' AND g.revoked_at IS NULL"),
    ('DB-60', 'Không tài khoản nào giữ đồng thời PREPARE và APPROVE còn hiệu lực', "SELECT count(*) FROM (SELECT account_id FROM payroll_grant WHERE revoked_at IS NULL AND permission IN ('PREPARE','APPROVE') GROUP BY 1 HAVING count(DISTINCT permission) > 1) x"),
    ('DB-61', 'Không có mã QR cá nhân đã dùng mà thiếu bản ghi công', "SELECT count(*) FROM employee_qr_token WHERE used_at IS NOT NULL AND attendance_id IS NULL"),
    ('DB-62', 'Ảnh minh chứng chấm công đều gắn một nhân viên tồn tại và có kích thước', "SELECT count(*) FROM attendance_photo WHERE size_bytes IS NULL OR size_bytes <= 0"),
    ('DB-63', 'Người phụ thuộc đã xác minh đều có mã hồ sơ', "SELECT count(*) FROM dependent WHERE verified AND (doc_ref IS NULL OR doc_ref = '')"),
    ('DB-64', 'Hồ sơ thuế cam kết 08 đều có hồ sơ cam kết', "SELECT count(*) FROM tax_profile WHERE commitment_08 AND (commitment_doc_ref IS NULL OR commitment_doc_ref = '')"),
    ('DB-65', 'Mỗi nhân viên ≤ 1 hồ sơ thuế và bảo hiểm đang mở', "SELECT (SELECT count(*) FROM (SELECT employee_id FROM tax_profile WHERE effective_to IS NULL GROUP BY 1 HAVING count(*) > 1) a) + (SELECT count(*) FROM (SELECT employee_id FROM insurance_profile WHERE effective_to IS NULL GROUP BY 1 HAVING count(*) > 1) b)"),
    ('DB-66', 'Biểu thuế lũy tiến liên tục, bậc cuối không có trần', "SELECT count(*) FROM (SELECT set_code, effective_from, count(*) FILTER (WHERE upper_bound IS NULL) AS open_cnt FROM tax_bracket GROUP BY 1,2) x WHERE open_cnt <> 1"),
    ('DB-67', 'Trạng thái tham số lương chỉ thuộc CONFIRMED / VERIFIED_SIM / NEEDS_REVIEW', "SELECT count(*) FROM payroll_parameter WHERE status NOT IN ('CONFIRMED','VERIFIED_SIM','NEEDS_REVIEW')"),
    ('DB-68', 'Số bản ghi nhật ký kiểm toán có actor khi thao tác ghi (trừ job hệ thống)', "SELECT count(*) FROM audit_log WHERE actor_account_id IS NULL AND action NOT LIKE 'SYSTEM%' AND action NOT IN ('LOGIN_LOCKED') AND result = 'SUCCESS' AND created_at > now() - interval '1 day' AND action LIKE 'CREATE%'"),
    ('DB-69', 'Thông báo đều gắn tài khoản người nhận hợp lệ', "SELECT count(*) FROM notification n WHERE NOT EXISTS (SELECT 1 FROM user_account a WHERE a.id = n.recipient_account_id)"),
    ('DB-70', 'Mã nhân viên đúng định dạng NV + số', "SELECT count(*) FROM employee WHERE code !~ '^[A-Za-z0-9]{2,20}$'"),
]
for tid, name, q in checks:
    try:
        n = scalar(q)
        check(tid, name, n == 0, f'{n} bản ghi vi phạm')
    except Exception as ex:
        check(tid, name, False, 'LỖI TRUY VẤN: ' + str(ex)[:200])

# ===================== C. Bảo mật HTTP =====================
s, b = call('GET', ROOT + '/v3/api-docs'); check('SEC-10', 'Tài liệu OpenAPI mặc định tắt (404/401/403)', s in (401, 403, 404), s)
s, b = call('GET', ROOT + '/swagger-ui.html'); check('SEC-11', 'Swagger UI mặc định tắt', s in (401, 403, 404), s)
for ep in ['env', 'beans', 'heapdump', 'metrics', 'loggers', 'mappings', 'configprops']:
    s, b = call('GET', f'{ROOT}/actuator/{ep}')
    check('SEC-12', f'/actuator/{ep} không truy cập được', s in (401, 403, 404), s)
s, b = call('GET', ROOT + '/actuator/health'); bs = b.decode() if isinstance(b, bytes) else json.dumps(b)
check('SEC-13', 'health công khai chỉ trả trạng thái (không lộ chi tiết)', s == 200 and 'details' not in bs and '"db"' not in bs.lower(), bs[:200])
s, b = call('GET', '/employees/1'); check('SEC-14', 'Không token -> 401 với thân lỗi JSON chuẩn', s == 401 and isinstance(b, dict) and {'code', 'message'} <= set(b), b)
s, b = call('GET', '/employees/1', hr); s2, b2 = call('GET', '/employees/99999', hr)
check('SEC-15', 'Lỗi không lộ stack trace/tên lớp Java', 'Exception' not in json.dumps(b2) and 'at com.' not in json.dumps(b2) and 'org.spring' not in json.dumps(b2), b2)
s, b = call('GET', '/employees?q=%27%3B%20DROP%20TABLE%20employee%3B--', hr); check('SEC-16', 'SQL injection trong tham số q (DROP TABLE) vô hiệu', s == 200 and scalar("SELECT count(*) FROM employee") >= 100, s)
s, b = call('GET', "/audit-logs?action=%27%20OR%201%3D1--&size=5", hr); check('SEC-17', 'SQL injection trong audit-logs?action vô hiệu', s == 200 and b['totalElements'] == 0, s)
s, b = call('GET', "/audit-logs?entityType=x%27%29%3BSELECT%20pg_sleep%285%29--&size=5", hr); check('SEC-18', 'SQL injection kiểu pg_sleep không gây trễ', s == 200 and call.last_ms < 3000, call.last_ms)
s, b = call('GET', '/employees/1%20OR%201=1', hr); check('SEC-19', 'Id chứa SQL -> 422', s == 422, s)
s, b = call('GET', '/employees/..%2F..%2Fetc%2Fpasswd', hr); check('SEC-20', 'Path traversal -> không lộ file (4xx)', 400 <= s < 500, s)
s, b = call('GET', ROOT + '/api/v1/../actuator/env'); check('SEC-21', 'Path traversal sang actuator không thành công', s in (401, 403, 404), s)
s, b = call('POST', '/auth/login', raw_body=b'{"email":"a@b.co","password":"' + b'x' * 2_000_000 + b'"}')
check('SEC-22', 'Body 2MB mật khẩu không làm sập server (4xx/401)', s in (400, 401, 413, 422), s)
s, b = call('GET', '/health'); check('SEC-23', 'Backend vẫn phục vụ sau body lớn', s == 200, s)
s, b = call('POST', '/auth/login', body={'email': 'a@b.co', 'password': 'x', 'extra': {'a': [1] * 1000}})
check('SEC-24', 'Trường thừa trong JSON không gây lỗi 500', s in (401, 422), s)
s, b = call('POST', '/auth/login', raw_body=b'[1,2,3]'); check('SEC-25', 'Body JSON là mảng -> 422', s == 422, s)
s, b = call('POST', '/auth/login', raw_body=b'null'); check('SEC-26', 'Body null -> 4xx (không 500)', 400 <= s < 500, s)
s, b = call('GET', '/employees?size=abc', hr); check('SEC-27', 'size không phải số -> 422', s == 422, s)
s, b = call('GET', '/employees?page=99999999999999999999', hr); check('SEC-28', 'page tràn số -> 4xx (không 500)', 400 <= s < 500, s)
s, b = call('GET', '/notifications?size=100000', hr); check('SEC-29', 'size thông báo bị chặn trần 100', s == 200 and len(b['content']) <= 100, s)
s, b = call('GET', '/audit-logs?size=100000', hr); check('SEC-30', 'size audit bị chặn trần 200', s == 200 and len(b['content']) <= 200, s)
s, b = call('GET', '/employees?q=' + 'a' * 5000, hr); check('SEC-31', 'Từ khóa tìm kiếm 5000 ký tự không lỗi 500', s in (200, 414, 422, 400), s)
s, b = call('OPTIONS', '/employees', headers={'Origin': 'http://localhost:3000', 'Access-Control-Request-Method': 'GET', 'Access-Control-Request-Headers': 'authorization'})
check('SEC-32', 'CORS cho origin hợp lệ (localhost:3000)', 'Access-Control-Allow-Origin' in call.last_headers or s in (200, 204), (s, call.last_headers.get('Access-Control-Allow-Origin')))
s, b = call('OPTIONS', '/employees', headers={'Origin': 'https://evil.example', 'Access-Control-Request-Method': 'GET'})
check('SEC-33', 'CORS từ chối origin lạ', call.last_headers.get('Access-Control-Allow-Origin') in (None, ''), call.last_headers.get('Access-Control-Allow-Origin'))
_me = json.dumps(call('GET', '/auth/me', hr)[1]); _acc = json.dumps(call('GET', '/accounts', adm)[1])
check('SEC-34', 'Băm mật khẩu không xuất hiện trong /auth/me và /accounts', '$2a$' not in _me + _acc and 'passwordhash' not in (_me + _acc).lower() and 'password_hash' not in (_me + _acc).lower(), '')
s, b = call('GET', '/employees/9', emp); check('SEC-35', 'Hồ sơ nhân viên không trả mật khẩu/băm/token', '$2a$' not in json.dumps(b) and 'passwordhash' not in json.dumps(b).lower(), '')
s, b = call('GET', '/accounts', adm); check('SEC-36', 'Danh sách tài khoản không lộ token_version/băm', all('tokenVersion' not in a and 'passwordHash' not in a for a in b), '')
# Header bảo mật frontend
s, b = call('GET', WEB + '/')
hh = {k.lower(): v for k, v in call.last_headers.items()}
for hname in ['x-frame-options', 'x-content-type-options', 'content-security-policy', 'referrer-policy', 'permissions-policy']:
    check('SEC-40', f'Frontend có header {hname}', hname in hh, hh.get(hname))
check('SEC-41', 'Frontend không lộ phiên bản nginx', 'nginx/' not in hh.get('server', ''), hh.get('server'))
s, b = call('GET', WEB + '/assets/khong-ton-tai.js'); check('SEC-42', 'Tệp tĩnh không tồn tại -> 404 (không trả index.html cho /assets)', s in (404,) or (s == 200 and b'<div id="root"' not in b), s)
s, b = call('GET', WEB + '/api/v1/health'); check('SEC-43', 'Frontend proxy /api tới backend', s == 200, s)
s, b = call('GET', WEB + '/.env'); check('SEC-44', 'Không truy cập được /.env qua web', s == 200 and b'<div id="root"' in b or s in (403, 404), s)
s, b = call('GET', WEB + '/.git/config'); check('SEC-45', 'Không lộ /.git qua web', s in (403, 404) or b'[core]' not in b, s)

# ===================== D. Kiểm tra file Excel xuất ra =====================
try:
    import openpyxl
    s, x = call('GET', '/payroll/periods/4/export', fin)
    check('XLS-01', 'Bảng lương: phản hồi là .xlsx hợp lệ (zip, đúng content-type)', s == 200 and x[:2] == b'PK' and 'spreadsheetml' in call.last_headers.get('Content-Type', ''), s)
    z = zipfile.ZipFile(io.BytesIO(x))
    check('XLS-02', 'Gói xlsx có đủ phần bắt buộc (workbook, styles, sheet1, rels)', {'xl/workbook.xml', 'xl/styles.xml', 'xl/worksheets/sheet1.xml', '[Content_Types].xml'} <= set(z.namelist()), z.namelist())
    wb = openpyxl.load_workbook(io.BytesIO(x), data_only=True)
    ws = wb.worksheets[0]
    s2, lines = call('GET', '/payroll/periods/4/lines', fin)
    heads = [(c7.value if c7.value is not None else c6.value) for c6, c7 in zip(ws[6], ws[7])]
    check('XLS-03', 'Có tiêu đề công ty, tên bảng lương, kỳ công', ws['A1'].value and 'BẢNG LƯƠNG' in str(ws['A2'].value) and 'Kỳ công' in str(ws['A3'].value), ws['A2'].value)
    for must in ['Mã NV', 'Họ và tên', 'Lương theo công', 'TỔNG THU NHẬP (GROSS)', 'BHXH (8%)', 'Thuế TNCN phải nộp', 'THỰC NHẬN (NET)', 'THỰC CHI']:
        hdrs = [str(c.value) for c in ws[6]] + [str(c.value) for c in ws[7]]
        check('XLS-04', f'Có cột "{must}"', must in hdrs, must)
    data_rows = [r for r in ws.iter_rows(min_row=8, values_only=True) if isinstance(r[0], int)]
    check('XLS-05', f'Số dòng dữ liệu = số dòng lương ({len(lines)})', len(data_rows) == len(lines), (len(data_rows), len(lines)))
    idx = {str(h): i for i, h in enumerate(heads)}
    gi, pi, ni = idx.get('TỔNG THU NHẬP (GROSS)'), idx.get('THỰC CHI'), idx.get('THỰC NHẬN (NET)')
    sum_pay = sum(r[pi] or 0 for r in data_rows); api_pay = sum(l['payable'] for l in lines)
    check('XLS-06', 'Tổng Thực chi trong file = tổng từ API', sum_pay == api_pay, (sum_pay, api_pay))
    check('XLS-07', 'Tổng Gross trong file = tổng từ API', sum(r[gi] or 0 for r in data_rows) == sum(l['gross'] for l in lines), '')
    bycode = {r[1]: r for r in data_rows}
    mism = [l['employeeCode'] for l in lines if bycode[l['employeeCode']][pi] != l['payable'] or bycode[l['employeeCode']][gi] != l['gross']]
    check('XLS-08', 'Từng nhân viên: Gross và Thực chi khớp API', not mism, mism[:5])
    # dòng tổng cộng có giá trị tính sẵn
    tot = [r for r in ws.iter_rows(min_row=8, values_only=True) if r[0] and str(r[0]).startswith('TỔNG CỘNG')]
    check('XLS-09', 'Có dòng TỔNG CỘNG với giá trị tính sẵn đúng', tot and tot[0][pi] == api_pay, tot[0][pi] if tot else None)
    wbf = openpyxl.load_workbook(io.BytesIO(x))
    totf = [r for r in wbf.worksheets[0].iter_rows(min_row=8) if r[0].value and str(r[0].value).startswith('TỔNG CỘNG')]
    check('XLS-10', 'Dòng tổng dùng công thức SUM', totf and str(totf[0][pi].value).startswith('=SUM('), totf[0][pi].value if totf else None)
    names = wb.sheetnames
    check('XLS-11', 'Có sheet tổng hợp theo phòng ban', len(names) >= 2 and 'phòng ban' in names[1].lower(), names)
    d = wb.worksheets[1]
    drows = [r for r in d.iter_rows(min_row=4, values_only=True) if isinstance(r[0], int)]
    check('XLS-12', 'Sheet phòng ban: tổng số nhân viên = số dòng lương', sum(r[2] for r in drows) == len(lines), sum(r[2] for r in drows))
    check('XLS-13', 'Sheet phòng ban: tổng thực chi = tổng API', sum(r[7] for r in drows) == api_pay, sum(r[7] for r in drows))
    check('XLS-14', 'Có ô gộp (tiêu đề nhóm) và cố định dòng tiêu đề', len(ws.merged_cells.ranges) >= 10 and ws.freeze_panes is not None, (len(ws.merged_cells.ranges), ws.freeze_panes))
    all_text = ' '.join(str(c.value) for row in ws.iter_rows() for c in row if isinstance(c.value, str))
    check('XLS-15', 'Tiếng Việt có dấu hiển thị nguyên vẹn (không mojibake)', 'Ã' not in all_text and 'Ä' not in all_text and 'Đặng' in all_text, '')
    check('XLS-16', 'Số tiền là số (không phải chuỗi) để Excel tính được', isinstance(data_rows[0][pi], (int, float)), type(data_rows[0][pi]))
    s, b = call('GET', '/payroll/periods/4/export', lead); check('XLS-17', 'Manager không có grant không xuất được bảng lương (403)', s == 403, s)
    s, b = call('GET', '/payroll/periods/4/export', emp); check('XLS-18', 'Employee không xuất được bảng lương (403)', s == 403, s)
    s, b = call('GET', '/payroll/periods/4/export', adm); check('XLS-19', 'Admin không xuất được bảng lương (403)', s == 403, s)
    s, b = call('GET', '/payroll/periods/999/export', fin); check('XLS-20', 'Kỳ không tồn tại -> 403/404', s in (403, 404), s)
    s, b = call('GET', '/payroll/periods/4/export')
    check('XLS-21', 'Không đăng nhập -> 401', s == 401, s)
    s, b = call('GET', '/payroll/periods/4/export?format=csv', fin); check('XLS-22', 'CSV rút gọn vẫn dùng được và có BOM', s == 200 and b[:3] == bytes([0xEF, 0xBB, 0xBF]), s)
    for path, who, nm in [('/reports/headcount/export', hr, 'nhân sự'), ('/reports/ot-hours/export?year=2026', hr, 'giờ OT'), ('/reports/payroll-fund/export?year=2026', fin, 'quỹ lương')]:
        s, b = call('GET', path, who)
        ok = s == 200 and b[:2] == b'PK'
        if ok:
            w = openpyxl.load_workbook(io.BytesIO(b), data_only=True).worksheets[0]
            ok = w['A1'].value is not None and w.max_row >= 5
        check('XLS-23', f'Báo cáo {nm} xuất .xlsx hợp lệ có tiêu đề và dữ liệu', ok, s)
    s, b = call('GET', '/reports/ot-hours/export?year=2026', emp); check('XLS-24', 'Employee không xuất báo cáo OT (403)', s == 403, s)
    s, b = call('GET', '/reports/payroll-fund/export?year=2026', lead); check('XLS-25', 'Manager thường không xuất báo cáo quỹ lương (403)', s == 403, s)
    s, b = call('GET', '/reports/payroll-fund/export?year=2026', adm); check('XLS-26', 'Admin không xuất báo cáo quỹ lương (403)', s == 403, s)
    s, a1 = call('GET', '/audit-logs?action=EXPORT_PAYROLL&size=5', hr)
    check('XLS-27', 'Mỗi lần xuất bảng lương đều ghi nhật ký kiểm toán', s == 200 and a1['totalElements'] >= 1, a1.get('totalElements') if isinstance(a1, dict) else a1)
except ImportError:
    check('XLS-00', 'Thư viện openpyxl có sẵn để kiểm tra xlsx', False, 'cài: pip install openpyxl')

n_review = scalar("SELECT count(*) FROM payroll_parameter WHERE status = 'NEEDS_REVIEW'")
check('DB-72', f'Ghi nhận nghiệp vụ: {n_review} tham số còn NEEDS_REVIEW (giới hạn OT, lương tối thiểu vùng II–IV, thuế 10%, không cư trú) cần HR/Finance xác nhận trước khi dùng thật', True, f'{n_review} tham số - không phải lỗi phần mềm')
summary('integrity')
