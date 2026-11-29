"""Luồng lương đầu-cuối + phân quyền + phiếu lương + adjustment + tham số + báo cáo.

Kỳ đang mở (11/2026) chưa kết thúc nên không chốt công được; script dựng kỳ thử 07/2026 trực tiếp trong CSDL
(API không cho tạo kỳ cũ hơn kỳ đã khóa) và sinh công đủ ngày, sau đó toàn bộ thao tác kỳ lương đi qua API thật.
Lệnh psql cấu hình bằng HRFLOW_PSQL (mặc định: docker compose exec -T db psql -U hr_payroll -d hr_payroll).
"""
import os
import shlex
import subprocess
import time

from h import *

PSQL = os.environ.get('HRFLOW_PSQL', 'docker exec -i hr-payroll-db-1 psql -U hr_payroll -d hr_payroll -tA')


def sql(q):
    r = subprocess.run(shlex.split(PSQL), input=q, capture_output=True, text=True, encoding='utf-8')
    if r.returncode != 0:
        raise RuntimeError(r.stderr)
    return r.stdout.strip()


SETUP = """
INSERT INTO payroll_period(period_year, period_month, start_date, end_date, pay_date, status, payment_status, created_by)
SELECT 2026, 7, '2026-07-01', '2026-07-31', '2026-08-05', 'DRAFT', 'UNPAID', (SELECT id FROM user_account WHERE email = 'nv004@hnqmedia.example')
WHERE NOT EXISTS (SELECT 1 FROM payroll_period WHERE period_year = 2026 AND period_month = 7);
INSERT INTO attendance_record(employee_id, work_date, check_in_at, check_out_at, method, scheduled_minutes, worked_minutes, status, confirmed_by, confirmed_at, note)
SELECT e.id, d::date, (d::date + wd.morning_start) AT TIME ZONE 'Asia/Ho_Chi_Minh',
       (d::date + COALESCE(wd.afternoon_end, wd.morning_end)) AT TIME ZONE 'Asia/Ho_Chi_Minh', 'MANUAL',
       (EXTRACT(EPOCH FROM (wd.morning_end - wd.morning_start)) + COALESCE(EXTRACT(EPOCH FROM (wd.afternoon_end - wd.afternoon_start)), 0)) / 60,
       (EXTRACT(EPOCH FROM (wd.morning_end - wd.morning_start)) + COALESCE(EXTRACT(EPOCH FROM (wd.afternoon_end - wd.afternoon_start)), 0)) / 60,
       'CONFIRMED', 1, now(), 'TEST-JULY'
FROM employee e
JOIN employee_schedule es ON es.employee_id = e.id AND es.effective_from <= '2026-07-31' AND (es.effective_to IS NULL OR es.effective_to >= '2026-07-01')
CROSS JOIN generate_series('2026-07-01'::date, '2026-07-31'::date, '1 day') d
JOIN work_schedule_day wd ON wd.schedule_id = es.schedule_id AND wd.day_of_week = EXTRACT(ISODOW FROM d)
WHERE e.hire_date <= d::date AND (e.termination_date IS NULL OR e.termination_date >= d::date)
  AND NOT EXISTS (SELECT 1 FROM holiday h WHERE h.holiday_date = d::date)
ON CONFLICT DO NOTHING;
SELECT id FROM payroll_period WHERE period_year = 2026 AND period_month = 7;
"""

hr, adm, emp, lead, dir_, fin = login(HR), login(ADMIN), login(EMP), login(LEAD), login(DIR), login(FIN)
P = int(sql(SETUP).splitlines()[-1])

# --- phân quyền ---
s, b = call('GET', '/payroll/periods', emp); check('PAY-01', 'Employee xem danh sách kỳ lương -> 403', s == 403, s)
s, b = call('GET', '/payroll/periods', adm); check('PAY-02', 'Admin xem danh sách kỳ lương -> 403', s == 403, s)
s, b = call('GET', '/payroll/periods/4', emp); check('PAY-02b', 'Employee xem chi tiết kỳ lương -> 403', s == 403, s)
s, b = call('GET', '/payroll/periods/4/lines', lead); check('PAY-03', 'Manager thường xem dòng lương -> 403', s == 403, s)
s, b = call('GET', '/payroll/periods/4/lines', fin); check('PAY-04', 'Finance (VIEW) xem dòng lương', s == 200 and len(b) > 0, s)
s, b = call('GET', '/payroll/periods/4/export', fin)
check('PAY-05', 'Xuất bảng lương ra Excel (.xlsx) với quyền VIEW', s == 200 and isinstance(b, bytes) and b[:2] == b'PK' and 'spreadsheetml' in call.last_headers.get('Content-Type', ''), (s, call.last_headers.get('Content-Type')))
s, b = call('GET', '/payroll/periods/4/export?format=csv', fin)
check('PAY-05b', 'Xuất CSV rút gọn có BOM UTF-8 (tương thích cũ)', s == 200 and b[:3] == bytes([0xEF, 0xBB, 0xBF]), s)
s, b = call('GET', '/payroll/periods/4/export', dir_); check('PAY-06', 'Giám đốc (chỉ APPROVE) xuất CSV -> 403', s == 403, s)
s, b = call('POST', '/payroll/periods', hr, {'year': 2026, 'month': 13, 'payDate': '2026-08-05'})
check('PAY-07a', 'Tạo kỳ tháng 13 -> 422', s == 422, s)
s, b = call('POST', '/payroll/periods', hr, {'year': 2026, 'month': 6, 'payDate': '2026-07-05'})
check('PAY-34', 'Tạo kỳ cũ hơn kỳ đã khóa (06/2026) -> 409', s == 409, (s, code(b)))
s, b = call('POST', '/payroll/periods', hr, {'year': 2027, 'month': 6, 'payDate': '2027-07-05'})
check('PAY-34b', 'Tạo kỳ quá xa tương lai (06/2027) -> 422', s == 422, (s, code(b)))
s, b = call('POST', '/payroll/periods', emp, {'year': 2026, 'month': 12})
check('PAY-07b', 'Employee tạo kỳ lương -> 403', s == 403, s)

# --- luồng kỳ 07 ---
s, b = call('POST', f'/payroll/periods/{P}/calculate', hr)
check('PAY-07', 'Tính lương khi chưa chốt công -> 422', s == 422 and code(b) == 'TIMESHEET_NOT_CLOSED', (s, b))
s, b = call('POST', f'/payroll/periods/{P}/close-timesheet', dir_); check('PAY-08', 'Giám đốc chốt công -> 403', s == 403, s)
s, b = call('POST', f'/payroll/periods/{P}/close-timesheet', hr); check('PAY-09', 'HR chốt công kỳ 07', s == 200 and b['timesheetClosed'], (s, str(b)[:300]))
s, b = call('POST', '/attendance/adjustments', login('nv020@hnqmedia.example'), {'workDate': '2026-07-10', 'method': 'MANUAL',
            'proposedCheckIn': '2026-07-10T01:00:00Z', 'proposedCheckOut': '2026-07-10T10:00:00Z', 'reason': 'x', 'evidence': 'y'})
check('PAY-10', 'Sau chốt công: sửa công tháng 07 -> 409 PERIOD_FROZEN', s == 409, (s, code(b)))
s, b = call('POST', f'/payroll/periods/{P}/reopen-timesheet', hr, {'reason': 'Mở lại kiểm thử'})
check('PAY-11', 'Mở lại chốt công', s == 200 and not b['timesheetClosed'], (s, str(b)[:200]))
call('POST', f'/payroll/periods/{P}/close-timesheet', hr)
t0 = time.time(); s, b = call('POST', f'/payroll/periods/{P}/calculate', hr, timeout=180); ms = (time.time() - t0) * 1000
check('PAY-12', f'Tính lương kỳ 07 ({ms:.0f} ms)', s == 200 and b['status'] == 'CALCULATED', (s, str(b)[:300]))
check('PERF-04', 'Tính lương < 10 s cho ~100 NV', ms < 10000, ms)
s, lines = call('GET', f'/payroll/periods/{P}/lines', hr)
bad = []
for l in lines:
    g, ins, pit, net, pay = l['gross'], l['insuranceTotal'], l['pit'], l.get('netEntitlement'), l.get('payable')
    if net is not None and abs(g - ins - pit - (l.get('legalDeductions') or 0) + (l.get('netAdjustment') or 0) - net) > 1:
        bad.append((l['employeeCode'], 'net'))
    if pay is not None and abs(net - (l.get('advanceRecovery') or 0) + (l.get('reimbursements') or 0) - pay) > 1:
        bad.append((l['employeeCode'], 'payable'))
check('PAY-13', 'Mọi dòng: Gross−BH−Thuế−Khấu trừ = Net; Net−Tạm ứng+Hoàn chi = Thực chi', lines and not bad, bad[:5])
l1 = next((l for l in lines if l['employeeCode'] == 'NV001'), None)
check('PAY-35', 'NV001 kỳ 07: Gross 33.230.000, BH 3.360.000, TNCN 62.000 (tính tay)',
      l1 and l1['gross'] == 33230000 and l1['insuranceTotal'] == 3360000 and l1['pit'] == 62000, l1 and (l1['gross'], l1['insuranceTotal'], l1['pit']))
l9 = next((l for l in lines if l['employeeCode'] == 'NV009'), None)
if l9:
    s, d = call('GET', f"/payroll/lines/{l9['id']}", hr); check('PAY-14', 'Chi tiết dòng lương có items', s == 200 and d.get('items'), s)
    s, d = call('GET', f"/payroll/lines/{l9['id']}", emp); check('PAY-15', 'NV xem dòng lương nội bộ -> 403', s == 403, s)
s, b = call('POST', f'/payroll/periods/{P}/approve', dir_); check('PAY-16', 'Duyệt khi chưa đối soát -> 409', s == 409 and code(b) == 'NOT_RECONCILED', (s, b))
s, b = call('POST', f'/payroll/periods/{P}/reconcile', hr, {'note': 'x'}); check('PAY-17', 'Người tính tự đối soát -> 403', s == 403, (s, code(b)))
s, b = call('POST', f'/payroll/periods/{P}/reconcile', fin, {'note': 'Đã đối chiếu'}); check('PAY-18', 'Finance đối soát', s == 200, (s, str(b)[:200]))
s, b = call('POST', f'/payroll/periods/{P}/approve', hr); check('PAY-19', 'HR (PREPARE) duyệt -> 403', s == 403, s)
s, b = call('POST', f'/payroll/periods/{P}/lock', fin); check('PAY-20', 'Khóa khi chưa duyệt -> 409', s == 409, s)
s, b = call('POST', f'/payroll/periods/{P}/approve', dir_); check('PAY-21', 'Giám đốc duyệt khi chưa có quyết định xung đột -> 409', s == 409 and code(b) == 'CONFLICT_OF_INTEREST', (s, code(b)))
s, b = call('POST', f'/payroll/periods/{P}/conflict-resolution', dir_, {'decisionRef': 'NQ-1', 'authorityConfirmedBy': 'HĐTV', 'authorityConfirmedAt': '2026-11-28', 'note': 'x'})
check('PAY-22', 'Giám đốc tự ghi quyết định xung đột -> 403', s == 403, (s, code(b)))
s, b = call('POST', f'/payroll/periods/{P}/conflict-resolution', hr, {'decisionRef': 'NQ', 'authorityConfirmedBy': 'HĐTV', 'authorityConfirmedAt': '2030-01-01', 'note': 'x'})
check('PAY-23', 'Ngày xác nhận ở tương lai -> 422', s == 422, (s, code(b)))
s, b = call('POST', f'/payroll/periods/{P}/conflict-resolution', hr, {'decisionRef': 'NQ-HDTV-2026-07', 'authorityConfirmedBy': 'Hội đồng thành viên', 'authorityConfirmedAt': '2026-11-28', 'note': 'x'})
check('PAY-24', 'HR ghi nhận quyết định xung đột', s == 200, (s, str(b)[:200]))
s, b = call('POST', f'/payroll/periods/{P}/approve', dir_); check('PAY-25', 'Giám đốc duyệt -> APPROVED', s == 200 and b['status'] == 'APPROVED', (s, str(b)[:200]))
s, b = call('POST', f'/payroll/periods/{P}/calculate', hr); check('PAY-26', 'Tính lại kỳ đã duyệt -> 409', s == 409, s)
s, b = call('POST', f'/payroll/periods/{P}/reopen', hr, {'reason': 'x'}); check('PAY-27', 'Mở lại kỳ đã duyệt -> 409', s == 409, s)
s, b = call('POST', f'/payroll/periods/{P}/lock', hr); check('PAY-28', 'HR khóa kỳ -> 403', s == 403, s)
s, b = call('POST', f'/payroll/periods/{P}/lock', fin); check('PAY-29', 'Finance khóa kỳ -> LOCKED', s == 200 and b['status'] == 'LOCKED', (s, str(b)[:200]))
s, b = call('POST', f'/payroll/periods/{P}/mark-paid', fin, {'paymentRef': '', 'paidDate': '2026-08-05'}); check('PAY-30', 'Chi trả thiếu số chứng từ -> 422', s == 422, s)
s, b = call('POST', f'/payroll/periods/{P}/mark-paid', fin, {'paymentRef': 'UNC-TEST-07', 'paidDate': '2030-01-01'}); check('PAY-31', 'Ngày chi trả ở tương lai -> 422', s == 422, s)
s, b = call('POST', f'/payroll/periods/{P}/mark-paid', fin, {'paymentRef': 'UNC-TEST-07', 'paidDate': '2026-08-05'}); check('PAY-32', 'Ghi nhận chi trả -> PAID', s == 200 and b['paymentStatus'] == 'PAID', (s, str(b)[:200]))
s, b = call('POST', f'/payroll/periods/{P}/mark-paid', fin, {'paymentRef': 'UNC-TEST-07', 'paidDate': '2026-08-05'}); check('PAY-33', 'Ghi chi trả lần 2 -> 409', s == 409, s)

print('  chờ job nền sinh phiếu lương (~35 s)...')
time.sleep(40)
s, b = call('GET', f'/payroll/periods/{P}/payslips', hr); check('PS-01', 'Phiếu lương được sinh sau khi khóa', s == 200 and len(b) >= 90, (s, len(b) if isinstance(b, list) else b))
s, mine = call('GET', '/payslips/me', emp)
check('PS-02', 'NV009 thấy phiếu lương kỳ 07', s == 200 and any((x.get('month') or x.get('periodMonth')) == 7 for x in mine), s)
my = next((x for x in mine if (x.get('month') or x.get('periodMonth')) == 7), None) if s == 200 else None
if my:
    s, b = call('GET', f"/payslips/{my['id']}", emp); check('PS-03', 'Xem chi tiết phiếu lương', s == 200, s)
    s, b = call('GET', f"/payslips/{my['id']}/pdf", emp); check('PS-04', 'Tải PDF phiếu lương', s == 200 and isinstance(b, bytes) and b[:4] == b'%PDF', s)
    other = login('nv020@hnqmedia.example')
    s, b = call('GET', f"/payslips/{my['id']}", other); check('PS-05', 'NV khác xem phiếu lương -> 404', s == 404, s)
    s, b = call('GET', f"/payslips/{my['id']}/pdf", other); check('PS-06', 'NV khác tải PDF -> 404', s == 404, s)
    s, b = call('GET', f"/payslips/{my['id']}", adm); check('PS-07', 'Admin xem phiếu lương -> 403/404', s in (403, 404), s)

# --- adjustment sau khóa ---
src = 'ADJ-' + str(int(time.time()))
s, b = call('POST', '/payroll/adjustments', hr, {'originPeriodId': 1, 'employeeId': 9, 'adjType': 'GROSS', 'amount': 500000, 'taxClass': 'TAXABLE', 'reason': 'x', 'evidence': 'y', 'sourceRef': src + 'a'})
check('PADJ-01', 'Adjustment cho kỳ chưa khóa -> 409', s == 409, s)
s, b = call('POST', '/payroll/adjustments', hr, {'originPeriodId': P, 'employeeId': 9, 'adjType': 'GROSS', 'amount': 0, 'taxClass': 'TAXABLE', 'reason': 'x', 'evidence': 'y', 'sourceRef': src + 'b'})
check('PADJ-02', 'Adjustment số tiền 0 -> 422', s == 422, s)
s, a = call('POST', '/payroll/adjustments', hr, {'originPeriodId': P, 'employeeId': 9, 'adjType': 'GROSS', 'amount': 500000, 'taxClass': 'TAXABLE', 'reason': 'Truy lĩnh', 'evidence': 'QD-01', 'sourceRef': src})
check('PADJ-03', 'Tạo adjustment truy lĩnh cho kỳ đã khóa', s == 201, (s, a))
s, b = call('POST', '/payroll/adjustments', hr, {'originPeriodId': P, 'employeeId': 9, 'adjType': 'GROSS', 'amount': 500000, 'taxClass': 'TAXABLE', 'reason': 'Truy lĩnh', 'evidence': 'QD-01', 'sourceRef': src})
check('PADJ-04', 'Trùng sourceRef -> 409', s == 409, s)
s, b = call('POST', '/payroll/adjustments', hr, {'originPeriodId': P, 'employeeId': 9, 'adjType': 'NET', 'amount': -999999999, 'reason': 'Truy thu', 'evidence': 'QD-02', 'sourceRef': src + 'c'})
check('PADJ-05', 'Adjustment vượt 3 lần Gross kỳ gốc -> 422', s == 422 and code(b) == 'ADJUSTMENT_TOO_LARGE', (s, code(b)))
if isinstance(a, dict) and a.get('id'):
    s, b = call('POST', f"/payroll/adjustments/{a['id']}/approve", hr, {}); check('PADJ-06', 'Người tạo tự duyệt adjustment -> 403', s == 403, s)
    s, b = call('POST', f"/payroll/adjustments/{a['id']}/approve", dir_, {'note': 'OK'}); check('PADJ-07', 'Giám đốc duyệt adjustment', s == 200, (s, str(b)[:200]))

# --- tham số ---
s, b = call('GET', '/parameters', emp); check('PRM-01', 'Employee xem tham số lương -> 403', s == 403, s)
s, b = call('GET', '/parameters', hr); check('PRM-02', 'HR xem tham số', s == 200 and len(b) > 0, s)
s, b = call('PUT', '/tax-brackets', hr, {'setCode': 'PIT_RESIDENT_2026', 'effectiveFrom': '2026-01-01', 'sourceRef': 'x',
                                         'brackets': [{'lowerBound': 0, 'upperBound': None, 'rate': 0.1}]})
check('PRM-05', 'Sửa biểu thuế đang dùng cho kỳ đã khóa -> 409', s in (409, 422), (s, code(b)))

# --- báo cáo, dashboard, audit ---
for path, who, exp in [('/reports/payroll-fund?year=2026', fin, 200), ('/reports/payroll-fund?year=2026', lead, 403),
                       ('/reports/headcount', lead, 200), ('/reports/headcount', emp, 403), ('/reports/ot-hours?year=2026', hr, 200),
                       ('/reports/ot-hours?year=1900', hr, 422), ('/reports/payroll-fund/export?year=2026', fin, 200),
                       ('/reports/headcount/export', hr, 200), ('/dashboard/summary', emp, 200), ('/audit-logs?size=5', hr, 200),
                       ('/audit-logs?size=5', emp, 403), ('/audit-logs?size=5', adm, 200), ('/job-runs', adm, 200)]:
    s, b = call('GET', path, who)
    check('RPT', f'{path} -> {exp}', s == exp, s)
s, b = call('GET', '/audit-logs?size=50&entityType=payroll_period', adm)
check('RPT-ADM', 'Admin xem audit kỳ lương bị ẩn before/after', s == 200 and all(r['beforeJson'] is None and r['afterJson'] is None for r in b['content']), s)
summary('payroll')
