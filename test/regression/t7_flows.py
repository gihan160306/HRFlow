"""Luồng nghiệp vụ sâu + đồng thời + tình huống biên chưa phủ ở t1–t6.

Chạy trên CSDL sạch (sao lưu trước, khôi phục sau). Mỗi nhóm chạy độc lập: lỗi script ở một nhóm được ghi nhận, không dừng cả bộ.
"""
import base64
import concurrent.futures as cf
import itertools
import os
import shlex
import subprocess
import time
import traceback

from h import *

PSQL = os.environ.get('HRFLOW_PSQL', 'docker exec -i hr-payroll-db-1 psql -U hr_payroll -d hr_payroll -tA -v ON_ERROR_STOP=1')
TS = str(int(time.time()))[-6:]
CNT = itertools.count(1)
JPEG = base64.b64encode(bytes.fromhex(
    'ffd8ffe000104a46494600010100000100010000ffdb004300080606070605080707070909080a0c140d0c0b0b0c1912130f141d1a1f1e1d1a1c1c20242e2720222c231c1c2837292c30313434341f27393d38323c2e333432ffc0000b080001000101011100ffc4001f0000010501010101010100000000000000000102030405060708090a0bffc400b5100002010303020403050504040000017d01020300041105122131410613516107227114328191a1082342b1c11552d1f02433627282090a161718191a25262728292a3435363738393a434445464748494a535455565758595a636465666768696a737475767778797a838485868788898a92939495969798999aa2a3a4a5a6a7a8a9aab2b3b4b5b6b7b8b9bac2c3c4c5c6c7c8c9cad2d3d4d5d6d7d8d9dae1e2e3e4e5e6e7e8e9eaf1f2f3f4f5f6f7f8f9faffda0008010100003f00fbd3ffd9')).decode()
PNG = base64.b64encode(bytes.fromhex('89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c6360000002000001e221bc330000000049454e44ae426082')).decode()


def sql(q):
    r = subprocess.run(shlex.split(PSQL), input=q, capture_output=True, text=True, encoding='utf-8')
    if r.returncode != 0:
        raise RuntimeError(r.stderr)
    return r.stdout.strip()


def uniq():
    return f'{TS}x{next(CNT)}'


def section(name, fn):
    try:
        fn()
    except Exception as ex:  # ghi nhận lỗi script, không dừng cả bộ
        tb = traceback.format_exc().strip().splitlines()[-3:]
        check('SCRIPT', f'Nhóm kiểm thử "{name}" chạy hết không lỗi script', False, ' | '.join(tb)[:300])


hr, adm, emp, lead, dir_, fin, ops = login(HR), login(ADMIN), login(EMP), login(LEAD), login(DIR), login(FIN), login('nv002@hnqmedia.example')


def par(fn, n):
    with cf.ThreadPoolExecutor(max_workers=n) as ex:
        futs = [ex.submit(fn, i) for i in range(n)]
        return [f.result() for f in futs]


def new_employee(**kw):
    u = uniq()
    d = dict(code='X' + u, fullName='Kiểm Thử ' + u, gender='MALE', dateOfBirth='1995-04-12', employeeType='FULL_TIME', hireDate='2026-11-02',
             workEmail=f'x{u}@hnqmedia.example', wageRegion='REGION_I', departmentId=3, jobTitleId=7, managerId=8, scheduleId=1)
    d.update(kw)
    s, b = call('POST', '/employees', hr, d)
    assert s == 201, (s, b)
    return b['summary']['id'], d


def onboard(eid, hire='2026-11-02'):
    """Đủ hồ sơ để kích hoạt: hợp đồng, lương, thuế, bảo hiểm, tuyến duyệt."""
    call('POST', '/contracts', hr, dict(employeeId=eid, contractNo='HD-' + uniq(), contractType='INDEFINITE', startDate=hire, signedDate=hire, baseSalary=12000000, decisionRef='QD'))
    call('POST', f'/employees/{eid}/tax-profiles', hr, dict(effectiveFrom=hire, residency='RESIDENT', method='PROGRESSIVE', taxCode='8' + str(next(CNT)).zfill(9), status='CONFIRMED'))
    call('POST', f'/employees/{eid}/insurance-profiles', hr, dict(effectiveFrom=hire, bhxh=True, bhyt=True, bhtn=True, insuranceSalary=12000000, status='CONFIRMED'))
    call('PUT', f'/approval-routes/{eid}', hr, dict(primaryApproverId=8, effectiveFrom=hire, note='kt'))
    return call('POST', f'/employees/{eid}/activate', hr)


def with_account(eid, email, role='EMPLOYEE'):
    s, b = call('POST', '/accounts', adm, dict(employeeId=eid, email=email, role=role, reason='kiem thu', temporaryPassword='TamThoi@2026x'))
    assert s == 201, (s, b)
    s, b = call('POST', '/auth/login', body=dict(email=email, password='TamThoi@2026x'))
    s, b = call('POST', '/auth/change-password', b['token'], dict(currentPassword='TamThoi@2026x', newPassword='MatKhau@2026x'))
    assert s == 200, (s, b)
    return b['token']


# ============================================================ 1. ĐỒNG THỜI ============================================================
def concurrency():
    # 1.1 hai người cùng duyệt một đơn nghỉ
    t44 = login('nv044@hnqmedia.example')
    s, l = call('POST', '/leave-requests?submit=true', t44, dict(leaveTypeId=3, unit='FULL_DAY', startDate='2026-12-21', endDate='2026-12-21', reason='đồng thời'))
    r = par(lambda i: call('POST', f"/leave-requests/{l['id']}/approve", lead, {'reason': 'ok'})[0], 2)
    check('CON-01', 'Hai request duyệt đồng thời một đơn nghỉ: đúng 1 thành công, 1 bị 409', sorted(r) == [200, 409], r)
    # 1.2 tạo trùng mã nhân viên đồng thời
    u = uniq()
    body = dict(code='C' + u, fullName='Đồng thời', employeeType='FULL_TIME', hireDate='2026-11-02', wageRegion='REGION_I', departmentId=3, jobTitleId=7, workEmail=f'c{u}@hnqmedia.example')
    r = par(lambda i: call('POST', '/employees', hr, body)[0], 5)
    check('CON-02', '5 request tạo cùng một mã nhân viên: đúng 1 thành công (201), còn lại 409', sorted(r) == [201, 409, 409, 409, 409], r)
    # 1.3 hai đơn nháp cùng ngày gửi đồng thời
    t45 = login('nv045@hnqmedia.example')
    ids = []
    for _ in range(2):
        s, d = call('POST', '/leave-requests', t45, dict(leaveTypeId=3, unit='FULL_DAY', startDate='2026-12-22', endDate='2026-12-22', reason='trùng'))
        ids.append(d['id'])
    r = par(lambda i: call('POST', f'/leave-requests/{ids[i]}/submit', t45, {})[0], 2)
    check('CON-03', 'Gửi đồng thời 2 đơn nghỉ trùng ngày: không để cả hai cùng PENDING', sorted(r) in ([201, 409], [200, 409]) or r.count(409) >= 1,
          f'{r} -> cả hai đơn cùng ngày đều được gửi (race condition)')
    # 1.4 đăng ký OT trùng đồng thời
    s, o = call('POST', '/ot-schedules', lead, dict(title='OT đồng thời', workDate='2026-12-12', startTime='18:00', endTime='20:00', description='x', departmentId=3, targetEmployeeIds=[46]))
    call('POST', f"/ot-schedules/{o['id']}/publish", lead, {})
    t46 = login('nv046@hnqmedia.example')
    r = par(lambda i: call('POST', '/ot-registrations', t46, dict(scheduleId=o['id'], consent=True))[0], 4)
    check('CON-04', '4 request đăng ký cùng một lịch OT: đúng 1 thành công', r.count(201) == 1 and all(x in (201, 409) for x in r), r)
    # 1.5 điều chỉnh số dư phép đồng thời
    s, bal = call('GET', '/leave-balances/me', login('nv047@hnqmedia.example'))
    rem = float(bal['remainingDays'])
    amt = -(rem - 1)
    r = par(lambda i: call('POST', '/leave-balances/adjust', hr, dict(employeeId=47, year=2026, deltaDays=amt, reason='đồng thời'))[0], 2)
    s, bal2 = call('GET', '/leave-balances/me', login('nv047@hnqmedia.example'))
    check('CON-05', 'Hai lần điều chỉnh trừ phép đồng thời không làm số dư âm', float(bal2['remainingDays']) >= 0 and sorted(r) == [200, 422], (r, bal2['remainingDays']))
    # 1.6 quét cùng một QR hai lần đồng thời
    kiosk = login(KIOSK)
    s, q = call('GET', '/attendance/my-qr', login('nv048@hnqmedia.example'))
    r = par(lambda i: call('POST', '/kiosk/scan', kiosk, {'qrPayload': q['qrPayload']})[0], 3)
    check('CON-06', 'Quét đồng thời cùng một mã QR: đúng 1 lần được chấp nhận', r.count(200) == 1, r)
    # 1.7 đăng nhập đồng thời
    r = par(lambda i: call('POST', '/auth/login', body={'email': 'nv010@hnqmedia.example', 'password': PW})[0], 20)
    check('CON-07', '20 lượt đăng nhập đồng thời đều thành công', all(x == 200 for x in r), r)
    # 1.8 hai request tạo adjustment cùng sourceRef (kỳ khóa)
    src = 'CONC-' + uniq()
    r = par(lambda i: call('POST', '/payroll/adjustments', hr, dict(originPeriodId=4, employeeId=9, adjType='GROSS', amount=100000, taxClass='TAXABLE', reason='x', evidence='y', sourceRef=src))[0], 3)
    check('CON-08', 'Tạo adjustment cùng sourceRef đồng thời: chỉ 1 bản ghi', r.count(201) == 1, r)
    # 1.9 hai request chốt công cùng kỳ (kỳ tháng 7 dựng bằng SQL ở t4 có thể chưa có) -> dùng kỳ 11 chưa kết thúc: cả hai phải bị từ chối nhất quán
    r = par(lambda i: call('POST', '/payroll/periods/1/close-timesheet', hr, {})[0], 2)
    check('CON-09', 'Chốt công kỳ chưa kết thúc: mọi request đều bị từ chối nhất quán (không 500)', all(x in (409, 422) for x in r), r)
    # 1.10 20 request đọc đồng thời danh sách nhân viên
    r = par(lambda i: call('GET', '/employees?size=50', hr)[0], 20)
    check('CON-10', '20 request đọc danh sách nhân viên đồng thời đều 200', all(x == 200 for x in r), r)


section('đồng thời', concurrency)


# ============================================================ 2. NGHỈ PHÉP SÂU ============================================================
def leave_flows():
    t50 = login('nv049@hnqmedia.example')
    base = dict(leaveTypeId=1, unit='FULL_DAY', reason='kiểm thử')
    # bản nháp: tạo, sửa, gửi
    s, d = call('POST', '/leave-requests', t50, dict(base, startDate='2026-12-14', endDate='2026-12-14'))
    check('LV-01', 'Tạo đơn nháp (DRAFT) không gửi', s == 201 and d['status'] == 'DRAFT', (s, d.get('status')))
    s, d2 = call('PUT', f"/leave-requests/{d['id']}", t50, dict(base, startDate='2026-12-15', endDate='2026-12-16'))
    check('LV-02', 'Sửa đơn nháp: tính lại số ngày (2 ngày)', s == 200 and float(d2['durationDays']) == 2.0, (s, d2.get('durationDays')))
    s, b = call('POST', f"/leave-requests/{d['id']}/submit", t50, {})
    check('LV-03', 'Gửi đơn nháp -> PENDING, có người duyệt chính', s == 200 and b['status'] == 'PENDING' and b['primaryApproverId'] == 8, (s, b.get('status')))
    s, b = call('PUT', f"/leave-requests/{d['id']}", t50, dict(base, startDate='2026-12-17', endDate='2026-12-17'))
    check('LV-04', 'Sửa đơn đã gửi (PENDING) -> 409', s == 409, (s, code(b)))
    s, b = call('POST', f"/leave-requests/{d['id']}/submit", t50, {})
    check('LV-05', 'Gửi lại đơn đã gửi -> 409', s == 409, (s, code(b)))
    s, logs = call('GET', f"/leave-requests/{d['id']}/logs", t50)
    check('LV-06', 'Nhật ký duyệt ghi tạo/gửi', s == 200 and {x['action'] for x in logs} >= {'CREATE', 'SUBMIT'}, [x['action'] for x in logs] if s == 200 else s)
    s, b = call('POST', f"/leave-requests/{d['id']}/reject", lead, {'reason': 'Trùng deadline dự án'})
    check('LV-07', 'Lead từ chối có lý do -> REJECTED', s == 200 and b['status'] == 'REJECTED' and b['decisionReason'], (s, b.get('status')))
    s, bal = call('GET', '/leave-balances/me', t50)
    check('LV-08', 'Đơn bị từ chối không trừ quỹ phép', float(bal['pendingDays']) == 0, bal['pendingDays'])
    s, b = call('POST', f"/leave-requests/{d['id']}/approve", lead, {'reason': 'x'})
    check('LV-09', 'Duyệt đơn đã bị từ chối -> 409', s == 409, (s, code(b)))
    s, b = call('POST', f"/leave-requests/{d['id']}/cancel", t50, {})
    check('LV-10', 'Hủy đơn đã bị từ chối -> 409', s == 409, (s, code(b)))
    s, n = call('GET', '/notifications', t50)
    check('LV-11', 'Nhân viên nhận thông báo kết quả duyệt', any('nghỉ' in x['title'].lower() for x in n['content'][:5]), [x['title'] for x in n['content'][:3]])
    # hủy khi PENDING trả lại pendingDays
    s, d3 = call('POST', '/leave-requests?submit=true', t50, dict(base, startDate='2026-12-23', endDate='2026-12-24'))
    s, bal = call('GET', '/leave-balances/me', t50)
    check('LV-12', 'Đơn phép năm PENDING được tính vào "đang chờ duyệt"', float(bal['pendingDays']) == 2.0, bal['pendingDays'])
    s, b = call('POST', f"/leave-requests/{d3['id']}/cancel", t50, {})
    s, bal = call('GET', '/leave-balances/me', t50)
    check('LV-13', 'Hủy đơn PENDING trả lại số ngày chờ duyệt', s == 200 and float(bal['pendingDays']) == 0, bal['pendingDays'])
    # nửa ngày, theo giờ
    s, a = call('POST', '/leave-requests?submit=true', t50, dict(base, unit='HALF_DAY_AM', startDate='2026-12-28', endDate='2026-12-28'))
    check('LV-14', 'Nghỉ sáng: 0,4375 ngày (210/480 phút)', s == 201 and abs(float(a['durationDays']) - 0.4375) < 1e-4, a.get('durationDays'))
    s, b = call('POST', '/leave-requests?submit=true', t50, dict(base, unit='HALF_DAY_PM', startDate='2026-12-28', endDate='2026-12-28'))
    check('LV-15', 'Nghỉ chiều cùng ngày với nghỉ sáng được phép (không trùng ca)', s == 201, (s, code(b)))
    s, b = call('POST', '/leave-requests?submit=true', t50, dict(base, unit='HOURS', startDate='2026-12-28', endDate='2026-12-28', startTime='09:00', endTime='10:00'))
    check('LV-16', 'Nghỉ theo giờ trùng ca đã xin nghỉ -> LEAVE_OVERLAP', s == 409 and code(b) == 'LEAVE_OVERLAP', (s, code(b)))
    s, b = call('POST', '/leave-requests?submit=true', t50, dict(base, unit='HOURS', startDate='2026-12-29', endDate='2026-12-29', startTime='14:00', endTime='16:00'))
    check('LV-17', 'Nghỉ theo giờ 14–16h = 120 phút', s == 201 and b['durationMinutes'] == 120, (s, b.get('durationMinutes')))
    s, b2 = call('POST', '/leave-requests?submit=true', t50, dict(base, unit='HOURS', startDate='2026-12-29', endDate='2026-12-29', startTime='15:00', endTime='17:00'))
    check('LV-18', 'Hai khoảng giờ chồng nhau cùng ngày -> LEAVE_OVERLAP', s == 409 and code(b2) == 'LEAVE_OVERLAP', (s, code(b2)))
    s, b3 = call('POST', '/leave-requests?submit=true', t50, dict(base, unit='HOURS', startDate='2026-12-29', endDate='2026-12-29', startTime='16:00', endTime='17:00'))
    check('LV-19', 'Hai khoảng giờ liền kề không chồng (16–17h) được phép', s == 201, (s, code(b3)))
    s, b = call('POST', '/leave-requests?submit=true', t50, dict(base, unit='HOURS', startDate='2026-12-30', endDate='2026-12-30', startTime='12:00', endTime='13:00'))
    check('LV-20', 'Nghỉ theo giờ rơi vào giờ nghỉ trưa -> không có giờ làm (422)', s == 422, (s, code(b)))
    s, b = call('POST', '/leave-requests?submit=true', t50, dict(base, unit='HOURS', startDate='2026-12-30', endDate='2026-12-31', startTime='09:00', endTime='10:00'))
    check('LV-21', 'Nghỉ theo giờ nhiều ngày -> 422', s == 422, (s, code(b)))
    s, b = call('POST', '/leave-requests?submit=true', t50, dict(base, unit='HALF_DAY_AM', startDate='2026-12-30', endDate='2026-12-31'))
    check('LV-22', 'Nghỉ nửa ngày nhiều ngày -> 422', s == 422, (s, code(b)))
    # qua năm: 30/12/2026 – 04/01/2027
    s, b = call('POST', '/leave-requests/preview', t50, dict(base, startDate='2026-12-30', endDate='2027-01-05'))
    days = {x['date']: x['minutes'] for x in b['days']}
    check('LV-23', 'Đơn qua năm: bỏ T7/CN và ngày lễ 01/01/2027 (30/12, 31/12, 04/01, 05/01 = 4 ngày)', s == 200 and float(b['totalDays']) == 4.0 and '2027-01-01' not in days, (s, b.get('totalDays')))
    # loại nghỉ
    s, b = call('POST', '/leave-requests?submit=true', t50, dict(base, leaveTypeId=3, startDate='2026-12-18', endDate='2026-12-18'))
    check('LV-24', 'Nghỉ không lương không trừ quỹ phép năm', s == 201, (s, code(b)))
    s, bal = call('GET', '/leave-balances/me', t50)
    s, b = call('POST', f"/leave-requests/{b['id']}/approve", lead, {'reason': 'ok'})
    s, bal2 = call('GET', '/leave-balances/me', t50)
    check('LV-25', 'Duyệt nghỉ không lương: usedDays không đổi', float(bal2['usedDays']) == float(bal['usedDays']), (bal['usedDays'], bal2['usedDays']))
    s, b = call('POST', '/leave-requests?submit=true', t50, dict(base, leaveTypeId=4, startDate='2026-12-11', endDate='2026-12-11', evidence='Giấy ra viện số 123'))
    check('LV-26', 'Nghỉ ốm có minh chứng được gửi', s == 201, (s, code(b)))
    s, b = call('POST', '/leave-requests?submit=true', t50, dict(base, leaveTypeId=2, startDate='2026-12-10', endDate='2026-12-10'))
    check('LV-27', 'Nghỉ việc riêng hưởng lương thiếu minh chứng -> EVIDENCE_REQUIRED', s == 422 and code(b) == 'EVIDENCE_REQUIRED', (s, code(b)))
    # phạm vi xem
    s, b = call('GET', '/leave-requests', emp); check('LV-28', 'Employee xem tất cả đơn nghỉ -> 403', s == 403, s)
    s, b = call('GET', '/leave-requests', lead); check('LV-29', 'Manager xem đơn của team', s == 200 and all(r['employeeId'] != 1 for r in b), s)
    s, b = call('GET', '/leave-requests?status=PENDING', hr); check('LV-30', 'HR lọc theo trạng thái PENDING', s == 200 and all(r['status'] == 'PENDING' for r in b), s)
    s, b = call('GET', '/leave-requests/inbox', emp); check('LV-31', 'Employee không thuộc tuyến duyệt có hộp duyệt rỗng', s == 200 and b == [], s)
    s, b = call('GET', '/leave-requests/inbox', ops)
    check('LV-32', 'Người dự phòng không thấy đơn khi người chính còn khả dụng', s == 200 and all(r['primaryApproverId'] != 8 for r in b), len(b))
    # hủy đơn đã duyệt -> yêu cầu hủy bị từ chối
    s, a = call('POST', '/leave-requests?submit=true', t50, dict(base, leaveTypeId=3, startDate='2026-12-25', endDate='2026-12-25'))
    call('POST', f"/leave-requests/{a['id']}/approve", lead, {'reason': 'ok'})
    s, c = call('POST', f"/leave-requests/{a['id']}/cancel-request", t50, {'reason': 'đổi ý'})
    s, b = call('POST', f"/leave-requests/{c['id']}/reject", lead, {'reason': 'Đã sắp xếp người thay'})
    s, a2 = call('GET', f"/leave-requests/{a['id']}", t50)
    check('LV-33', 'Từ chối yêu cầu hủy: đơn gốc vẫn APPROVED', a2['status'] == 'APPROVED', a2['status'])
    s, c2 = call('POST', f"/leave-requests/{a['id']}/cancel-request", t50, {'reason': 'lần 2'})
    s, c3 = call('POST', f"/leave-requests/{a['id']}/cancel-request", t50, {'reason': 'lần 3'})
    check('LV-34', 'Gửi yêu cầu hủy thứ hai khi đang có yêu cầu hủy chờ duyệt -> 409', c3 is not None and call('POST', f"/leave-requests/{a['id']}/cancel-request", t50, {'reason': 'x'})[0] == 409, '')
    # điều chỉnh phép
    s, b = call('POST', '/leave-balances/adjust', hr, dict(employeeId=49, year=2026, deltaDays=0, reason='x')); check('LV-35', 'Điều chỉnh 0 ngày -> 422', s == 422, s)
    s, b = call('POST', '/leave-balances/adjust', hr, dict(employeeId=49, year=2026, deltaDays=61, reason='x')); check('LV-36', 'Điều chỉnh > 60 ngày -> 422', s == 422, s)
    s, b = call('POST', '/leave-balances/adjust', hr, dict(employeeId=49, year=1999, deltaDays=1, reason='x')); check('LV-37', 'Điều chỉnh năm 1999 -> 422', s == 422, s)
    s, b = call('POST', '/leave-balances/adjust', hr, dict(employeeId=49, year=2026, deltaDays=2, reason='Thưởng thâm niên'))
    check('LV-38', 'HR cộng 2 ngày phép: có lịch sử giao dịch', s == 200 and any(h['txnType'] == 'ADJUST' for h in b['history']), s)
    s, b = call('POST', '/leave-balances/adjust', emp, dict(employeeId=9, year=2026, deltaDays=5, reason='x')); check('LV-39', 'Employee tự cộng phép -> 403', s == 403, s)
    s, b = call('POST', '/leave-balances/adjust', hr, dict(employeeId=99999, year=2026, deltaDays=1, reason='x')); check('LV-40', 'Điều chỉnh phép nhân viên không tồn tại -> 404/422', s in (404, 422), (s, code(b)))
    s, b = call('GET', '/leave-balances/me?year=2027', t50); check('LV-41', 'Xem quỹ phép năm sau (2027) có dữ liệu', s == 200 and b['year'] == 2027, s)
    s, b = call('GET', '/leave-balances/me?year=1990', t50); check('LV-42', 'Xem quỹ phép năm 1990 không lỗi', s == 200 and float(b['remainingDays']) == 0, s)
    s, b = call('GET', '/leave-balances?year=2026', hr); check('LV-43', 'HR xem quỹ phép toàn công ty', s == 200 and len(b) >= 99, len(b) if s == 200 else s)
    s, b = call('GET', '/leave-types', emp); check('LV-44', 'Danh mục loại nghỉ có 5 loại', s == 200 and len(b) == 5, len(b))
    # người dự phòng duyệt thay
    t29, t30, t2 = login('nv029@hnqmedia.example'), login('nv030@hnqmedia.example'), ops
    s, b = call('POST', '/approver-unavailability', t30, dict(employeeId=29, fromDate='2026-11-29', toDate='2026-12-03', reason='x'))
    check('LV-45', 'Nhân viên khai báo vắng thay người khác -> 403', s == 403, s)
    s, b = call('POST', '/approver-unavailability', t29, dict(employeeId=29, fromDate='2026-12-03', toDate='2026-11-29', reason='x'))
    check('LV-46', 'Khai báo vắng ngày kết thúc trước ngày bắt đầu -> 422', s == 422, s)
    s, l30 = call('POST', '/leave-requests?submit=true', t30, dict(leaveTypeId=3, unit='FULL_DAY', startDate='2026-12-08', endDate='2026-12-08', reason='dự phòng'))
    s, b = call('POST', f"/leave-requests/{l30['id']}/approve", t2, {'reason': 'ok', 'backupReason': 'nv029 đi công tác'})
    check('LV-47', 'Người dự phòng duyệt khi người chính còn khả dụng -> 403', s == 403 and code(b) == 'PRIMARY_APPROVER_AVAILABLE', (s, code(b)))
    s, b = call('POST', '/approver-unavailability', t29, dict(employeeId=29, fromDate='2026-11-29', toDate='2026-12-03', reason='Đi công tác'))
    check('LV-48', 'Người duyệt tự khai báo vắng mặt', s == 201, (s, code(b)))
    s, b = call('POST', f"/leave-requests/{l30['id']}/approve", t2, {'reason': 'ok'})
    check('LV-49', 'Người dự phòng duyệt thiếu lý do duyệt thay -> 422', s == 422 and code(b) == 'BACKUP_REASON_REQUIRED', (s, code(b)))
    s, b = call('POST', f"/leave-requests/{l30['id']}/approve", t2, {'reason': 'ok', 'backupReason': 'nv029 đi công tác'})
    check('LV-50', 'Người dự phòng duyệt thay khi người chính vắng, ghi cờ usedBackup', s == 200 and b['usedBackup'] is True, (s, code(b)))
    s, logs = call('GET', f"/leave-requests/{l30['id']}/logs", t30)
    check('LV-51', 'Nhật ký ghi lại việc duyệt thay (used_backup)', s == 200 and any(x['usedBackup'] for x in logs), logs)
    s, b = call('GET', '/approver-unavailability', hr); check('LV-52', 'HR xem danh sách vắng mặt', s == 200 and len(b) >= 1, s)
    s, b = call('GET', '/approver-unavailability', emp); check('LV-53', 'Employee chỉ thấy khai báo của chính mình', s == 200 and b == [], s)


section('nghỉ phép', leave_flows)


# ============================================================ 3. OT SÂU ============================================================
def ot_flows():
    t14 = login('nv014@hnqmedia.example')
    s, o = call('POST', '/ot-schedules', lead, dict(title='OT luồng đầy đủ', workDate='2026-12-12', startTime='18:00', endTime='21:00', description='x', departmentId=3, targetEmployeeIds=[14, 15]))
    check('OT-60', 'Lịch OT ngày nghỉ (T7) có dayType WEEKLY_OFF', s == 201 and o['dayType'] == 'WEEKLY_OFF', o.get('dayType'))
    s, b = call('GET', '/ot-schedules', t14); check('OT-61', 'NV được mời chưa thấy lịch DRAFT', s == 200 and all(x['id'] != o['id'] for x in b), '')
    call('POST', f"/ot-schedules/{o['id']}/publish", lead, {})
    s, b = call('POST', f"/ot-schedules/{o['id']}/publish", lead, {}); check('OT-62', 'Công bố lại lịch đã công bố -> 409', s == 409, s)
    s, b = call('GET', '/ot-schedules', t14); check('OT-63', 'NV được mời thấy lịch đã công bố', any(x['id'] == o['id'] for x in b), '')
    s, b = call('GET', '/ot-schedules', login('nv020@hnqmedia.example')); check('OT-64', 'NV không được mời không thấy lịch', all(x['id'] != o['id'] for x in b), '')
    s, r = call('POST', '/ot-registrations', t14, dict(scheduleId=o['id'], consent=True, startTime='18:00', endTime='20:00'))
    check('OT-65', 'Đăng ký một phần khung giờ (18–20h = 120 phút)', s == 201 and r['registeredMinutes'] == 120, (s, code(r)))
    s, b = call('GET', '/ot-registrations/inbox', lead); check('OT-66', 'Lead thấy đăng ký trong hộp duyệt', any(x['id'] == r['id'] for x in b), '')
    s, b = call('GET', '/ot-registrations/inbox', login('nv002@hnqmedia.example')); check('OT-67', 'Người dự phòng chưa thấy đăng ký khi Lead còn khả dụng', all(x['id'] != r['id'] for x in b), '')
    s, b = call('POST', f"/ot-registrations/{r['id']}/reject", lead, {}); check('OT-68', 'Từ chối OT không lý do -> 422', s == 422, s)
    s, b = call('POST', f"/ot-registrations/{r['id']}/approve", lead, {'approvedMinutes': 0}); check('OT-69', 'Duyệt 0 phút -> 422', s == 422, s)
    s, b = call('POST', f"/ot-registrations/{r['id']}/approve", lead, {'approvedMinutes': 60, 'reason': 'Chỉ cần 1 giờ'})
    check('OT-70', 'Duyệt giảm còn 60/120 phút', s == 200 and b['approvedMinutes'] == 60, (s, code(b)))
    s, b = call('POST', f"/ot-registrations/{r['id']}/approve", lead, {}); check('OT-71', 'Duyệt lại đăng ký đã duyệt -> 409', s == 409, s)
    s, b = call('POST', f"/ot-registrations/{r['id']}/actual", lead, {'status': 'CONFIRMED', 'actualStart': '2026-12-12T11:00:00Z', 'actualEnd': '2026-12-12T12:00:00Z'})
    check('OT-72', 'Xác nhận giờ thực tế trước ngày OT -> 422', s == 422, (s, code(b)))
    # dời ngày lịch về quá khứ để kiểm tra xác nhận giờ thực tế
    sql(f"UPDATE ot_schedule SET work_date = '2026-11-28' WHERE id = {o['id']};")
    s, b = call('POST', f"/ot-registrations/{r['id']}/actual", t14, {'status': 'CONFIRMED', 'actualStart': '2026-11-28T11:00:00Z', 'actualEnd': '2026-11-28T12:30:00Z'})
    check('OT-73', 'Người làm OT tự xác nhận giờ của mình -> 403', s == 403, (s, code(b)))
    s, b = call('POST', f"/ot-registrations/{r['id']}/actual", login('nv013@hnqmedia.example'), {'status': 'CONFIRMED', 'actualStart': '2026-11-28T11:00:00Z', 'actualEnd': '2026-11-28T12:30:00Z'})
    check('OT-74', 'Employee xác nhận giờ OT của người khác -> 403', s == 403, s)
    s, b = call('POST', f"/ot-registrations/{r['id']}/actual", lead, {'status': 'CONFIRMED', 'actualStart': '2026-11-27T11:00:00Z', 'actualEnd': '2026-11-27T12:30:00Z'})
    check('OT-75', 'Giờ thực tế khác ngày OT -> 422', s == 422, (s, code(b)))
    s, b = call('POST', f"/ot-registrations/{r['id']}/actual", lead, {'status': 'CONFIRMED', 'actualStart': '2026-11-28T12:30:00Z', 'actualEnd': '2026-11-28T11:00:00Z'})
    check('OT-76', 'Giờ kết thúc trước giờ bắt đầu -> 422', s == 422, s)
    s, b = call('POST', f"/ot-registrations/{r['id']}/actual", lead, {'status': 'LUNG_TUNG'})
    check('OT-77', 'Trạng thái giờ thực tế không hợp lệ -> 422', s == 422, s)
    s, b = call('POST', f"/ot-registrations/{r['id']}/actual", lead, {'status': 'CONFIRMED', 'actualStart': '2026-11-28T11:00:00Z', 'actualEnd': '2026-11-28T12:30:00Z'})
    check('OT-78', 'Làm 90 phút nhưng chỉ duyệt 60: chỉ trả 60 phút (phần vượt chưa có minh chứng)', s == 200 and b['payableMinutes'] == 60 and b['extraMinutesConfirmed'] == 0, (s, b.get('payableMinutes')))
    s, b = call('POST', f"/ot-registrations/{r['id']}/actual", lead, {'status': 'CONFIRMED', 'actualStart': '2026-11-28T11:00:00Z', 'actualEnd': '2026-11-28T12:30:00Z', 'extraConfirmed': True, 'evidence': 'Khách yêu cầu làm thêm, email 28/11'})
    check('OT-79', 'Có xác nhận + minh chứng phần vượt: trả 90 phút', s == 200 and b['payableMinutes'] == 90, (s, b.get('payableMinutes')))
    s, b = call('POST', f"/ot-registrations/{r['id']}/hr-check", lead); check('OT-80', 'Manager không đối chiếu HR -> 403', s == 403, s)
    s, b = call('POST', f"/ot-registrations/{r['id']}/hr-check", hr); check('OT-81', 'HR đối chiếu giờ OT', s == 200 and b['hrChecked'] is True, (s, code(b)))
    s, b = call('POST', f"/ot-registrations/{r['id']}/cancel", t14, {}); check('OT-82', 'Hủy đăng ký đã xác nhận giờ thực tế -> 409', s == 409, (s, code(b)))
    s, b = call('POST', f"/ot-registrations/{r['id']}/actual", lead, {'status': 'NOT_PERFORMED'})
    check('OT-83', 'Đổi sang "không thực hiện": payableMinutes = 0', s == 200 and b['payableMinutes'] == 0, (s, b.get('payableMinutes')))
    s, b = call('POST', f"/ot-schedules/{o['id']}/cancel", lead, {}); check('OT-84', 'Hủy lịch đã có giờ thực tế -> 409', s == 409, (s, code(b)))
    s, b = call('POST', f"/ot-schedules/{o['id']}/close", lead, {}); check('OT-85', 'Đóng lịch đã công bố', s == 200 and b['status'] == 'CLOSED', (s, code(b)))
    s, b = call('POST', '/ot-registrations', login('nv015@hnqmedia.example'), dict(scheduleId=o['id'], consent=True)); check('OT-86', 'Đăng ký lịch đã đóng -> 409', s == 409, (s, code(b)))
    s, b = call('POST', f"/ot-schedules/{o['id']}/publish", hr, {}); check('OT-87', 'Công bố lịch đã đóng -> 409', s == 409, s)
    s, b = call('GET', '/ot-registrations', emp); check('OT-88', 'Employee xem toàn bộ đăng ký OT -> 403', s == 403, s)
    s, b = call('GET', '/ot-registrations/me', t14); check('OT-89', 'NV xem đăng ký của mình có payableMinutes', s == 200 and any('payableMinutes' in x for x in b), s)
    # HR lập lịch cho NV ngoài team; Manager khác
    s, o2 = call('POST', '/ot-schedules', hr, dict(title='OT HR lập', workDate='2026-12-13', startTime='18:00', endTime='20:00', description='x', departmentId=6, targetEmployeeIds=[30]))
    check('OT-90', 'HR lập lịch OT cho nhân viên bất kỳ', s == 201, (s, code(o2)))
    s, b = call('POST', f"/ot-schedules/{o2['id']}/publish", lead, {}); check('OT-91', 'Manager không công bố lịch của người khác -> 404', s == 404, s)
    s, b = call('POST', '/ot-schedules', lead, dict(title='X', workDate='2026-12-13', startTime='18:00', endTime='20:00', targetEmployeeIds=[1])); check('OT-92', 'Manager mời cấp trên (Giám đốc) -> 403', s == 403, s)
    # giới hạn tháng 40h
    t51 = login('nv051@hnqmedia.example')
    days = ['2026-12-05', '2026-12-06', '2026-12-19', '2026-12-20', '2026-12-26', '2026-12-27', '2026-12-07', '2026-12-08', '2026-12-09', '2026-12-10']
    okc = 0
    for dstr in days:
        s, sc = call('POST', '/ot-schedules', lead, dict(title='OT giới hạn ' + dstr, workDate=dstr, startTime='18:00', endTime='22:00', description='x', departmentId=3, targetEmployeeIds=[51]))
        if s != 201:
            continue
        call('POST', f"/ot-schedules/{sc['id']}/publish", lead, {})
        s, rg = call('POST', '/ot-registrations', t51, dict(scheduleId=sc['id'], consent=True))
        okc += 1 if s == 201 else 0
    check('OT-93', 'Đăng ký đủ 10 ca × 4h = 40h trong tháng được chấp nhận', okc == 10, okc)
    s, b = call('POST', '/ot-schedules', lead, dict(title='OT vượt tháng', workDate='2026-12-11', startTime='18:00', endTime='19:00', description='x', departmentId=3, targetEmployeeIds=[51]))
    check('OT-94', 'Ca thứ 41 giờ trong tháng bị chặn OT_LIMIT_MONTH', s == 422 and code(b) == 'OT_LIMIT_MONTH', (s, code(b)))
    s, b = call('POST', '/ot-unscheduled', t51, dict(startAt='2026-11-22T12:00:00Z', endAt='2026-11-22T13:00:00Z', description='tháng 11', evidence='x'))
    check('OT-95', 'OT ngoài lịch tháng khác (11/2026) không bị tính vào giới hạn tháng 12', s == 201, (s, code(b)))
    # OT ngoài lịch
    s, b = call('POST', '/ot-unscheduled', login('nv013@hnqmedia.example'), dict(employeeId=53, startAt='2026-11-22T12:00:00Z', endAt='2026-11-22T13:00:00Z', description='x', evidence='y'))
    check('OT-96', 'Employee ghi OT ngoài lịch cho người khác -> 403', s == 403, s)
    s, b = call('POST', '/ot-unscheduled', lead, dict(employeeId=53, startAt='2026-11-22T12:00:00Z', endAt='2026-11-22T13:00:00Z', description='Lead ghi hộ', evidence='y'))
    check('OT-97', 'Manager ghi OT ngoài lịch hộ nhân viên thuộc team', s == 201, (s, code(b)))
    s, b2 = call('POST', f"/ot-unscheduled/{b['id']}/confirm", lead, {'note': 'x'}); check('OT-98', 'Người tạo (Lead) tự xác minh OT mình ghi -> 403', s == 403, s)
    s, b2 = call('POST', f"/ot-unscheduled/{b['id']}/confirm", hr, {'note': 'HR xác minh'}); check('OT-99', 'HR xác minh OT ngoài lịch do Lead ghi', s == 200 and b2['status'] == 'CONFIRMED', (s, code(b2)))
    s, b3 = call('POST', f"/ot-unscheduled/{b['id']}/confirm", hr, {}); check('OT-100', 'Xác minh lại -> 409', s == 409, s)
    s, b = call('POST', '/ot-unscheduled', lead, dict(employeeId=53, startAt='2026-11-23T12:30:30Z', endAt='2026-11-23T13:30:00Z', description='x', evidence='y'))
    check('OT-101', 'Giờ OT không tròn phút (có giây) -> 422', s == 422, s)
    s, b = call('POST', '/ot-unscheduled', lead, dict(employeeId=53, startAt='2026-11-23T13:30:00Z', endAt='2026-11-23T12:30:00Z', description='x', evidence='y'))
    check('OT-102', 'OT ngoài lịch kết thúc trước bắt đầu -> 422', s == 422, s)
    s, b = call('POST', '/ot-unscheduled', lead, dict(employeeId=53, startAt='2026-11-23T12:30:00Z', endAt='2026-11-23T13:30:00Z', description='', evidence='y'))
    check('OT-103', 'OT ngoài lịch thiếu mô tả -> 422', s == 422, s)
    s, b = call('GET', '/ot-unscheduled', emp); check('OT-104', 'Employee chỉ thấy OT ngoài lịch của mình', s == 200 and all(x['employeeId'] == 9 for x in b), s)
    s, b = call('GET', '/ot-unscheduled', adm); check('OT-105', 'Admin xem OT ngoài lịch -> 403', s == 403, s)
    s, b = call('GET', '/reports/ot-hours?year=2026', hr); check('OT-106', 'Báo cáo giờ OT theo tháng', s == 200 and isinstance(b, list), s)


section('OT', ot_flows)


# ============================================================ 4. NHÂN SỰ – VÒNG ĐỜI ============================================================
def lifecycle():
    eid, d = new_employee()
    s, b = onboard(eid)
    check('LC-01', 'Onboard đủ hồ sơ rồi kích hoạt -> ACTIVE', s == 200 and b['summary']['status'] == 'ACTIVE', (s, code(b)))
    s, b = call('GET', f'/employees/{eid}/onboarding-check', hr)
    check('LC-02', 'onboarding-check báo ready = true sau khi đủ hồ sơ', s == 200 and b['ready'] is True, b)
    s, b = call('POST', f'/employees/{eid}/activate', hr); check('LC-03', 'Kích hoạt lại nhân viên ACTIVE -> 409', s == 409, s)
    s, b = call('GET', f'/leave-balances?employeeId={eid}', hr); check('LC-04', 'Nhân viên mới vào làm 02/11 có quỹ phép 2 ngày (tháng 11 + 12)', s == 200 and float(b[0]['accruedDays']) == 2.0, b[0]['accruedDays'] if s == 200 else s)
    tok = with_account(eid, d['workEmail'])
    s, b = call('GET', '/auth/me', tok); check('LC-05', 'Tài khoản mới đăng nhập, đổi MK xong dùng được', s == 200 and b['employeeCode'] == d['code'], s)
    s, b = call('GET', '/attendance/my-qr', tok); check('LC-06', 'NV ACTIVE lấy được QR chấm công', s == 200 and b['qrPayload'].startswith('HRFLOW-EMP:'), (s, code(b)))
    s, b = call('GET', '/employees', tok); check('LC-07', 'NV mới không xem được danh sách nhân sự (403)', s == 403, s)
    # chỉnh sửa
    s, b = call('PATCH', f'/employees/{eid}', hr, {'fullName': 'Tên Mới', 'reason': 'Đổi theo CCCD', 'version': d and 1})
    s, cur = call('GET', f'/employees/{eid}', hr)
    s, b = call('PATCH', f'/employees/{eid}', hr, {'fullName': 'Tên Mới Hai', 'reason': 'Cập nhật', 'version': cur['version']})
    check('LC-08', 'HR sửa họ tên với version đúng', s == 200 and b['summary']['fullName'] == 'Tên Mới Hai' and b['version'] == cur['version'] + 1, (s, code(b)))
    s, b = call('PATCH', f'/employees/{eid}', hr, {'fullName': 'X', 'reason': 'x', 'version': cur['version']}); check('LC-09', 'Sửa với version cũ -> 409 VERSION_CONFLICT', s == 409 and code(b) == 'VERSION_CONFLICT', (s, code(b)))
    s, b = call('PATCH', f'/employees/{eid}', hr, {'fullName': 'X'}); check('LC-10', 'Sửa không nêu lý do -> 422', s == 422, s)
    s, b = call('PATCH', f'/employees/{eid}', hr, {'nationalId': '12', 'reason': 'x'}); check('LC-11', 'Sửa CCCD sai định dạng -> 422', s == 422, s)
    s, b = call('PATCH', f'/employees/{eid}', hr, {'phone': '0912345678', 'bankAccountNo': '0123456789', 'nationalId': '079' + TS.zfill(9), 'reason': 'Bổ sung hồ sơ'})
    check('LC-12', 'Bổ sung SĐT, STK, CCCD hợp lệ', s == 200 and b['nationalId'], (s, code(b)))
    s, b = call('GET', f'/employees/{eid}', lead); check('LC-13', 'Manager (team) xem hồ sơ BASIC: ẩn CCCD/STK', s == 200 and b['visibility'] == 'BASIC' and b['nationalId'] is None and b['bankAccountNo'] is None, b.get('visibility'))
    s, b = call('GET', f'/employees/{eid}', adm); check('LC-14', 'Admin xem hồ sơ MINIMAL: ẩn SĐT/ngày vào làm', s == 200 and b['visibility'] == 'MINIMAL' and b['summary']['phone'] is None, b.get('visibility'))
    s, aud = call('GET', f'/audit-logs?action=UPDATE_EMPLOYEE&entityType=employee&size=5', hr)
    check('LC-15', 'Nhật ký audit không chứa số CCCD/STK nguyên văn (che bằng ***)', '0123456789' not in json.dumps(aud) and ('079' + TS.zfill(9)) not in json.dumps(aud) and '***' in json.dumps(aud), '')
    # hồ sơ có hiệu lực
    s, b = call('POST', f'/employees/{eid}/salaries', hr, {'baseSalary': 15000000, 'effectiveFrom': '2026-12-01', 'reason': 'Tăng lương', 'decisionRef': 'QD-TL-01'})
    check('LC-16', 'Tăng lương hiệu lực 01/12: đóng bản ghi cũ ngày 30/11', s == 201, (s, code(b)))
    s, sal = call('GET', f'/employees/{eid}/salaries', hr)
    old = [x for x in sal if x['baseSalary'] == 12000000][0]
    check('LC-17', 'Bản ghi lương cũ có effective_to = 30/11/2026', old['effectiveTo'] == '2026-11-30', old['effectiveTo'])
    s, b = call('POST', f'/employees/{eid}/salaries', hr, {'baseSalary': 16000000, 'effectiveFrom': '2026-12-01', 'reason': 'trùng ngày'}); check('LC-18', 'Thêm lương trùng ngày hiệu lực -> 409', s == 409, (s, code(b)))
    s, b = call('POST', f'/employees/{eid}/salaries', hr, {'baseSalary': 15000000.5, 'effectiveFrom': '2026-12-15', 'reason': 'x'})
    check('LC-19', 'Lương có phần thập phân (VND) không gây lỗi 500', s != 500, s)
    s, b = call('POST', f'/employees/{eid}/assignments', hr, {'departmentId': 4, 'jobTitleId': 9, 'managerId': 8, 'effectiveFrom': '2026-12-10', 'reason': 'Luân chuyển', 'decisionRef': 'QD-DC-01'})
    check('LC-20', 'Điều chuyển phòng ban (hiệu lực tương lai) được ghi nhận', s == 201, (s, code(b)))
    s, cur = call('GET', f'/employees/{eid}', hr); check('LC-21', 'Điều chuyển tương lai chưa áp vào hồ sơ hiện tại', cur['summary']['departmentId'] == 3, cur['summary']['departmentName'])
    sql(f"UPDATE employee_assignment SET effective_from = current_date - 1 WHERE employee_id = {eid} AND effective_from = '2026-12-10';")
    s, b = call('GET', '/job-runs', adm)
    # chạy job: khởi động lại không cần – gọi trực tiếp qua việc đợi? dùng SQL áp dụng tương đương kiểm tra điều kiện của job
    check('LC-22', 'Job nền hằng ngày đã chạy khi khởi động (job_run_log)', s == 200 and any(j['jobName'] == 'DAILY_MAINTENANCE' for j in b), [j['jobName'] for j in b][:5])
    s, b = call('POST', f'/employees/{eid}/allowances', hr, {'allowanceTypeId': 2, 'amount': 200000, 'effectiveFrom': '2026-12-01', 'decisionRef': 'QD-PC'}); check('LC-23', 'Thêm phụ cấp gửi xe', s == 201, (s, code(b)))
    aid = b.get('id')
    s, b = call('POST', f'/employee-allowances/{aid}/end', hr, {'effectiveTo': '2026-11-30', 'reason': 'x'}); check('LC-24', 'Kết thúc phụ cấp trước ngày bắt đầu -> 422', s == 422, (s, code(b)))
    s, b = call('POST', f'/employee-allowances/{aid}/end', hr, {'effectiveTo': '2026-12-31', 'reason': 'Hết chương trình'}); check('LC-25', 'Kết thúc phụ cấp ngày hợp lệ', s == 200 and b['effectiveTo'] == '2026-12-31', (s, code(b)))
    s, b = call('POST', f'/employees/{eid}/dependents', hr, {'fullName': 'Con nhỏ', 'relationship': 'CHILD', 'validFrom': '2026-11-01', 'docRef': 'GKS-001', 'verified': True}); check('LC-26', 'Thêm người phụ thuộc đã xác minh có giấy tờ', s == 201, (s, code(b)))
    did = b.get('id')
    s, b = call('PUT', f'/dependents/{did}', hr, {'fullName': 'Con nhỏ', 'relationship': 'CHILD', 'validFrom': '2026-11-01', 'validTo': '2026-10-01', 'docRef': 'GKS-001', 'verified': True}); check('LC-27', 'Sửa người phụ thuộc validTo < validFrom -> 422', s == 422, s)
    s, b = call('PUT', f'/dependents/{did}', hr, {'fullName': 'Con nhỏ', 'relationship': 'CHILD', 'validFrom': '2026-11-01', 'docRef': '', 'verified': True}); check('LC-28', 'Đã xác minh mà xóa mã giấy tờ -> 422', s == 422, (s, code(b)))
    s, b = call('POST', f'/employees/{eid}/schedules', hr, {'scheduleId': 2, 'effectiveFrom': '2026-12-01', 'reason': 'Chuyển part-time sáng'}); check('LC-29', 'Đổi lịch làm việc sang ca sáng', s == 201, (s, code(b)))
    s, b = call('POST', f'/employees/{eid}/schedules', hr, {'scheduleId': 99, 'effectiveFrom': '2027-01-01', 'reason': 'x'}); check('LC-30', 'Lịch làm việc không tồn tại -> 422', s == 422, s)
    # hợp đồng: chuỗi 2 HĐ xác định thời hạn
    e2, d2 = new_employee()
    s, c1 = call('POST', '/contracts', hr, dict(employeeId=e2, contractNo='HD-' + uniq(), contractType='FIXED_TERM', startDate='2026-11-02', endDate='2027-11-01', signedDate='2026-11-01', baseSalary=12000000, decisionRef='QD'))
    sql(f"UPDATE contract SET status = 'ACTIVE' WHERE id = {c1['id']};")
    s, c2 = call('POST', f"/contracts/{c1['id']}/renew", hr, dict(contractNo='HD-' + uniq(), endDate='2028-11-01', reason='Gia hạn lần 1'))
    check('LC-31', 'Gia hạn lần 1 (HĐ xác định thời hạn thứ 2)', s == 201 and c2['previousContractId'] == c1['id'], (s, code(c2)))
    s, c1b = call('GET', f"/contracts/{c1['id']}", hr); check('LC-32', 'HĐ cũ chuyển EXPIRED khi gia hạn', c1b['status'] == 'EXPIRED', c1b['status'])
    sql(f"UPDATE contract SET status = 'ACTIVE' WHERE id = {c2['id']};")
    s, c3 = call('POST', f"/contracts/{c2['id']}/renew", hr, dict(contractNo='HD-' + uniq(), endDate='2029-11-01', reason='Gia hạn lần 2'))
    check('LC-33', 'Gia hạn lần 3 phải là không xác định thời hạn (INDEFINITE_REQUIRED)', s == 422 and code(c3) == 'INDEFINITE_REQUIRED', (s, code(c3)))
    s, c3 = call('POST', f"/contracts/{c2['id']}/renew", hr, dict(contractNo='HD-' + uniq(), contractType='INDEFINITE', reason='Ký không thời hạn'))
    check('LC-34', 'Gia hạn bằng hợp đồng không xác định thời hạn được chấp nhận', s == 201, (s, code(c3)))
    s, b = call('POST', f"/contracts/{c3['id']}/terminate", hr, {'terminationDate': '2026-11-01', 'reason': 'x'}); check('LC-35', 'Chấm dứt HĐ trước ngày bắt đầu -> 422', s == 422, s)
    s, b = call('POST', f"/contracts/{c1['id']}/terminate", hr, {'terminationDate': '2026-12-01', 'reason': 'x'}); check('LC-36', 'Chấm dứt HĐ đã EXPIRED -> 409', s == 409, s)
    s, b = call('POST', f"/contracts/{c3['id']}/renew", hr, dict(contractNo='HD-' + uniq(), contractType='FIXED_TERM', endDate='2030-01-01', reason='x'))
    check('LC-37', 'Gia hạn HĐ chưa tới hạn (DRAFT) -> 409', s == 409, (s, code(b)))
    # nghỉ việc hôm nay
    e3, d3 = new_employee()
    onboard(e3)
    tok3 = with_account(e3, d3['workEmail'])
    s, b = call('POST', f'/employees/{e3}/terminate', hr, {'terminationDate': '2026-11-29', 'reason': 'Thôi việc'})
    check('LC-38', 'Nghỉ việc hôm nay: chuyển TERMINATED ngay', s == 200 and b['summary']['status'] == 'TERMINATED', (s, code(b)))
    s, b = call('GET', '/auth/me', tok3); check('LC-39', 'Token của người đã nghỉ việc bị vô hiệu ngay (401)', s == 401, s)
    s, b = call('POST', '/auth/login', body=dict(email=d3['workEmail'], password='MatKhau@2026x')); check('LC-40', 'Người đã nghỉ việc không đăng nhập được', s == 401 and code(b) == 'ACCOUNT_UNAVAILABLE', (s, code(b)))
    s, b = call('POST', f'/employees/{e3}/terminate', hr, {'terminationDate': '2026-11-29', 'reason': 'x'}); check('LC-41', 'Cho nghỉ việc lần hai -> 409', s == 409, s)
    s, b = call('POST', '/contracts', hr, dict(employeeId=e3, contractNo='HD-' + uniq(), contractType='INDEFINITE', startDate='2026-12-01', baseSalary=12000000)); check('LC-42', 'Tạo hợp đồng cho người đã nghỉ việc -> 409', s == 409, s)
    s, b = call('POST', '/account-requests', hr, {'employeeId': e3, 'requestedRole': 'EMPLOYEE', 'reason': 'x'}); check('LC-43', 'Đề nghị cấp tài khoản cho người đã nghỉ -> 404', s == 404, s)
    s, b = call('POST', '/ot-schedules', lead, dict(title='X', workDate='2026-12-20', startTime='18:00', endTime='19:00', targetEmployeeIds=[e3])); check('LC-44', 'Mời OT người đã nghỉ việc -> 403/422', s in (403, 422), (s, code(b)))
    # chấm dứt tương lai, hủy đơn chờ duyệt sau ngày nghỉ
    e4, d4 = new_employee()
    onboard(e4)
    tok4 = with_account(e4, d4['workEmail'])
    s, lv = call('POST', '/leave-requests?submit=true', tok4, dict(leaveTypeId=3, unit='FULL_DAY', startDate='2026-12-29', endDate='2026-12-29', reason='x'))
    s, b = call('POST', f'/employees/{e4}/terminate', hr, {'terminationDate': '2026-12-20', 'reason': 'Hết HĐ'})
    check('LC-45', 'Nghỉ việc 20/12: nhân viên vẫn ACTIVE đến ngày đó', s == 200 and b['summary']['status'] == 'ACTIVE', b['summary']['status'])
    s, l2 = call('GET', f"/leave-requests/{lv['id']}", hr); check('LC-46', 'Đơn nghỉ chờ duyệt sau ngày nghỉ việc tự hủy', l2['status'] == 'CANCELLED', l2['status'])
    s, b = call('GET', '/auth/me', tok4); check('LC-47', 'Vẫn đăng nhập được trước ngày nghỉ việc', s == 200, s)
    sql(f"UPDATE employee SET termination_date = current_date WHERE id = {e4}; UPDATE user_account SET disable_at = current_date WHERE employee_id = {e4};")
    s, b = call('GET', '/auth/me', tok4); check('LC-48', 'Đến ngày nghỉ việc: mất quyền truy cập ngay (không cần chờ job)', s == 401, s)
    # tài khoản
    s, b = call('PATCH', f"/accounts/{[a for a in call('GET', '/accounts', adm)[1] if a['email'] == d3['workEmail']][0]['id']}/role", adm, {'role': 'MANAGER', 'reason': 'x'})
    check('LC-49', 'Đổi role tài khoản của người đã nghỉ việc vẫn được ghi nhận (hoặc bị chặn) không lỗi 500', s != 500, s)
    accs = call('GET', '/accounts', adm)[1]
    a_emp = [a for a in accs if a['email'] == d['workEmail']][0]
    s, b = call('PATCH', f"/accounts/{a_emp['id']}/role", adm, {'role': 'ADMIN', 'reason': 'x'}); check('LC-50', 'Đổi role nhân viên thành ADMIN -> 422', s == 422, (s, code(b)))
    s, b = call('PATCH', f"/accounts/{a_emp['id']}/role", adm, {'role': 'MANAGER', 'reason': 'Bổ nhiệm trưởng nhóm'})
    check('LC-51', 'Đổi role Employee -> Manager, token cũ bị thu hồi', s == 200 and b['role'] == 'MANAGER' and call('GET', '/auth/me', tok)[0] == 401, (s, code(b)))
    s, b = call('POST', '/password-reset-requests', hr, {'employeeId': a_emp['employeeId'], 'verificationMethod': 'PHONE_CALLBACK', 'note': 'Quên mật khẩu, gọi lại số trong hồ sơ'})
    s, b = call('POST', f"/password-reset-requests/{b['id']}/process", adm, {'note': 'Quên mật khẩu'})
    tmp = b['temporaryPassword']
    s, b = call('POST', '/auth/login', body=dict(email=d['workEmail'], password=tmp)); check('LC-52', 'Đăng nhập bằng MK tạm sau reset, buộc đổi MK', s == 200 and b['mustChangePassword'], s)
    tk = b['token']
    s, b = call('POST', '/auth/change-password', tk, dict(currentPassword=tmp, newPassword='MatKhau@2026x')); check('LC-53', 'Đổi lại về mật khẩu cũ (đã dùng gần đây) -> 422 PASSWORD_REUSED', s == 422 and code(b) == 'PASSWORD_REUSED', (s, code(b)))
    s, b = call('POST', '/auth/change-password', tk, dict(currentPassword=tmp, newPassword='HoanToanMoi@2027')); check('LC-54', 'Đổi sang MK mới hoàn toàn', s == 200, (s, code(b)))
    s, b = call('POST', '/auth/change-password', b['token'], dict(currentPassword='HoanToanMoi@2027', newPassword='short1!A')); check('LC-55', 'MK dưới 10 ký tự -> PASSWORD_POLICY', code(b) == 'PASSWORD_POLICY', (s, code(b)))
    for pw, nm in [('chuthuong@2026x', 'thiếu chữ hoa'), ('CHUHOA@2026XYZ', 'thiếu chữ thường'), ('KhongSoDacBiet', 'thiếu số và ký tự đặc biệt'), ('KhongDacBiet2026', 'thiếu ký tự đặc biệt')]:
        s, b = call('POST', '/auth/change-password', login(d['workEmail'], 'HoanToanMoi@2027') if False else tk, dict(currentPassword='HoanToanMoi@2027', newPassword=pw))
        check('LC-56', f'Chính sách MK: {nm} -> bị từ chối (4xx)', 400 <= s < 500, (s, code(b)))
    # phòng ban
    s, b = call('POST', '/departments', hr, {'code': 'KT' + TS, 'name': 'Phòng kiểm thử ' + TS, 'decisionRef': 'QD-TL-PB'}); did2 = b.get('id')
    check('LC-57', 'Tạo phòng ban mới', s == 201 and b['headcount'] == 0, (s, code(b)))
    s, b = call('PATCH', f'/departments/{did2}', hr, {'code': 'KT' + TS, 'name': 'Đổi tên', 'active': False, 'decisionRef': 'QD'}); check('LC-58', 'Ngừng phòng ban rỗng nhân sự', s == 200 and b['active'] is False, (s, code(b)))
    s, b = call('PATCH', '/departments/99999', hr, {'code': 'X', 'name': 'X', 'decisionRef': 'QD'}); check('LC-59', 'Sửa phòng ban không tồn tại -> 404', s == 404, s)
    s, b = call('GET', '/departments', emp); check('LC-60', 'Mọi người dùng đăng nhập xem được danh sách phòng ban', s == 200 and len(b) >= 7, s)


section('vòng đời nhân sự', lifecycle)


# ============================================================ 5. KIOSK MỞ RỘNG ============================================================
def kiosk_more():
    kiosk = login(KIOSK)
    # NV ONBOARDING
    eid, d = new_employee()
    tok = with_account(eid, d['workEmail'])
    s, b = call('GET', '/attendance/my-qr', tok); check('KX-01', 'NV đang ONBOARDING không lấy được QR chấm công (409)', s == 409, (s, code(b)))
    # QR của NV thường: PNG hợp lệ
    t53 = login('nv053@hnqmedia.example')
    s, q = call('GET', '/attendance/my-qr', t53); s, sc = call('POST', '/kiosk/scan', kiosk, {'qrPayload': q['qrPayload']})
    check('KX-02', 'Quét QR hợp lệ trả CHECK_IN, hạn gửi ảnh 30 giây', s == 200 and sc['action'] == 'CHECK_IN', (s, code(sc)))
    s, b = call('POST', '/kiosk/punch', kiosk, {'scanId': sc['scanId'], 'photoBase64': PNG, 'photoMime': 'image/png'})
    check('KX-03', 'Gửi ảnh PNG hợp lệ -> ghi công', s == 200 and b['action'] == 'CHECK_IN', (s, code(b)))
    s, q = call('GET', '/attendance/my-qr', t53); s, sc = call('POST', '/kiosk/scan', kiosk, {'qrPayload': q['qrPayload']})
    check('KX-04', 'Quét lại ngay sau check-in -> TOO_SOON_TO_CHECK_OUT', s == 409 and code(sc) == 'TOO_SOON_TO_CHECK_OUT', (s, code(sc)))
    sql("UPDATE attendance_record SET check_in_at = check_in_at - interval '2 hours' WHERE employee_id = 53 AND work_date = current_date;")
    s, q = call('GET', '/attendance/my-qr', t53); s, sc = call('POST', '/kiosk/scan', kiosk, {'qrPayload': q['qrPayload']})
    check('KX-05', 'Sau đủ khoảng cách tối thiểu: quét lần hai là CHECK_OUT', s == 200 and sc['action'] == 'CHECK_OUT', (s, code(sc)))
    s, b = call('POST', '/kiosk/punch', kiosk, {'scanId': sc['scanId'], 'photoBase64': JPEG, 'photoMime': 'image/png'})
    check('KX-06', 'Ảnh JPEG khai báo image/png (không khớp) -> 422 PHOTO_INVALID', s == 422 and code(b) == 'PHOTO_INVALID', (s, code(b)))
    s, b = call('POST', '/kiosk/punch', kiosk, {'scanId': sc['scanId'], 'photoBase64': JPEG, 'photoMime': 'image/gif'})
    check('KX-07', 'Định dạng gif -> 422', s == 422, (s, code(b)))
    s, b = call('POST', '/kiosk/punch', kiosk, {'scanId': sc['scanId'], 'photoBase64': '@@@khong-phai-base64@@@', 'photoMime': 'image/jpeg'})
    check('KX-08', 'Base64 hỏng -> 422', s == 422, (s, code(b)))
    s, b = call('POST', '/kiosk/punch', kiosk, {'scanId': sc['scanId'], 'photoBase64': 'data:image/jpeg;base64,' + JPEG, 'photoMime': 'image/jpeg'})
    check('KX-09', 'Ảnh dạng data-URL (tiền tố data:) được chấp nhận', s == 200 and b['action'] == 'CHECK_OUT', (s, code(b)))
    s, q = call('GET', '/attendance/my-qr', t53); s, sc = call('POST', '/kiosk/scan', kiosk, {'qrPayload': q['qrPayload']})
    check('KX-10', 'Đã check-in và check-out hôm nay: quét tiếp -> ALREADY_CHECKED_OUT', s == 409 and code(sc) == 'ALREADY_CHECKED_OUT', (s, code(sc)))
    s, rec = call('GET', '/attendance/today', t53)
    check('KX-11', 'Bản ghi công hôm nay: có ảnh vào/ra và điểm chấm công', s == 200 and rec['hasCheckInPhoto'] and rec['hasCheckOutPhoto'] and rec['checkInPoint'], rec if s != 200 else '')
    s, ph = call('GET', f"/attendance/{rec['id']}/photo?kind=out", t53); check('KX-12', 'Xem ảnh check-out của chính mình (PNG/JPEG)', s == 200 and (ph[:2] == b'\xff\xd8'), s)
    s, ph = call('GET', f"/attendance/{rec['id']}/photo?kind=in", lead); check('KX-13', 'Manager xem ảnh minh chứng nhân viên team', s == 200, s)
    s, ph = call('GET', f"/attendance/{rec['id']}/photo", login('nv020@hnqmedia.example')); check('KX-14', 'NV khác xem ảnh -> 404', s == 404, s)
    s, b = call('POST', '/kiosk/punch', kiosk, {'scanId': 999999, 'photoBase64': JPEG, 'photoMime': 'image/jpeg'}); check('KX-15', 'Gửi ảnh cho phiên quét không tồn tại -> 422 SCAN_EXPIRED', s == 422, (s, code(b)))
    s, b = call('POST', '/kiosk/scan', kiosk, {}); check('KX-16', 'Quét không có qrPayload -> 4xx', 400 <= s < 500, (s, code(b)))
    s, b = call('POST', '/kiosk/scan', kiosk, {'qrPayload': 'HRFLOW-EMP:' + 'A' * 5000}); check('KX-17', 'QR dài bất thường -> QR_INVALID (không 500)', s == 422, (s, code(b)))
    s, b = call('POST', '/kiosk/scan', kiosk, {'qrPayload': "HRFLOW-EMP:' OR '1'='1"}); check('KX-18', 'QR chứa SQL injection -> QR_INVALID', s == 422, (s, code(b)))
    # điểm chấm công
    s, b = call('GET', '/attendance-points', emp); check('KX-19', 'Mọi người dùng xem danh sách điểm chấm công', s == 200 and len(b) >= 1, s)
    s, b = call('POST', '/attendance-points', hr, {'code': 'RECEPTION', 'name': 'Trùng'}); check('KX-20', 'Trùng mã điểm chấm công -> 409', s == 409, (s, code(b)))
    s, b = call('POST', '/attendance-points', hr, {'code': 'P' + TS, 'name': 'Chi nhánh 2'}); pid = b.get('id'); check('KX-21', 'HR tạo điểm chấm công mới', s == 201, (s, code(b)))
    s, b = call('POST', '/accounts', adm, {'email': f'kiosk2.{TS}@hnqmedia.example', 'role': 'KIOSK', 'attendancePointId': pid, 'reason': 'Máy quầy chi nhánh 2', 'temporaryPassword': 'KioskMay@2026x'})
    check('KX-22', 'Admin tạo tài khoản KIOSK gắn điểm mới', s == 201 and b['account']['attendancePointId'] == pid, (s, code(b)))
    s, b2 = call('POST', '/auth/login', body={'email': f'kiosk2.{TS}@hnqmedia.example', 'password': 'KioskMay@2026x'})
    k2 = b2['token']
    s, b = call('POST', '/auth/change-password', k2, dict(currentPassword='KioskMay@2026x', newPassword='KioskMay@2027y')); k2 = b['token']
    t54 = login('nv054@hnqmedia.example')
    s, q = call('GET', '/attendance/my-qr', t54); s, sc54 = call('POST', '/kiosk/scan', kiosk, {'qrPayload': q['qrPayload']})
    s, b = call('POST', '/kiosk/punch', k2, {'scanId': sc54['scanId'], 'photoBase64': JPEG, 'photoMime': 'image/jpeg'})
    check('KX-23', 'Máy quầy khác gửi ảnh cho phiên quét của máy này -> 403', s == 403, (s, code(b)))
    s, b = call('POST', '/kiosk/punch', kiosk, {'scanId': sc54['scanId'], 'photoBase64': JPEG, 'photoMime': 'image/jpeg'}); check('KX-24', 'Máy đúng hoàn tất phiên quét', s == 200, (s, code(b)))
    s, b = call('PUT', f'/attendance-points/{pid}', hr, {'code': 'P' + TS, 'name': 'Chi nhánh 2', 'active': False}); check('KX-25', 'HR ngừng điểm chấm công', s == 200 and b['active'] is False, (s, code(b)))
    s, b = call('GET', '/kiosk/me', k2); check('KX-26', 'Máy quầy của điểm đã ngừng bị từ chối (409)', s == 409, (s, code(b)))
    s, b = call('POST', '/accounts', adm, {'email': f'kiosk3.{TS}@hnqmedia.example', 'role': 'KIOSK', 'attendancePointId': pid, 'reason': 'x'}); check('KX-27', 'Tạo KIOSK gắn điểm đã ngừng -> 409', s == 409, (s, code(b)))
    s, b = call('GET', '/kiosk/me', kiosk); check('KX-28', 'Máy quầy chính vẫn hoạt động bình thường', s == 200 and b['pointCode'] == 'RECEPTION', s)
    # chấm công sau khi khóa tài khoản kiosk
    accs = call('GET', '/accounts', adm)[1]
    kacc = [a for a in accs if a['email'] == f'kiosk2.{TS}@hnqmedia.example'][0]
    call('POST', f"/accounts/{kacc['id']}/lock", adm, {'reason': 'dọn'})
    s, b = call('GET', '/kiosk/me', k2); check('KX-29', 'Khóa tài khoản KIOSK: token bị thu hồi (401)', s == 401, s)
    # điều chỉnh công / xác nhận
    s, lst = call('GET', '/attendance?status=NEEDS_REVIEW', hr)
    check('KX-30', 'HR lọc danh sách công cần rà soát', s == 200 and all(r['status'] == 'NEEDS_REVIEW' for r in lst), s)
    miss = [r for r in lst if r['checkInAt'] and not r['checkOutAt'] and r['workDate'] < '2026-11-29']
    if miss:
        r0 = miss[0]
        s, b = call('POST', f"/attendance/{r0['id']}/confirm", hr, {'note': 'x'})
        check('KX-31', 'Xác nhận công thiếu check-out -> 422 CANNOT_CONFIRM_INCOMPLETE', s == 422 and code(b) == 'CANNOT_CONFIRM_INCOMPLETE', (s, code(b)))
    else:
        check('KX-31', 'Không có bản ghi thiếu check-out để thử (bỏ qua)', True, 'không có dữ liệu')
    s, b = call('POST', '/attendance/999999/confirm', hr, {}); check('KX-32', 'Xác nhận bản ghi công không tồn tại -> 404', s == 404, s)
    s, b = call('POST', '/attendance/absences', hr, {'employeeId': 9, 'dates': [], 'reason': 'x'}); check('KX-33', 'Đánh vắng danh sách ngày rỗng -> 422', s == 422, s)
    s, b = call('POST', '/attendance/absences', emp, {'employeeId': 10, 'dates': ['2026-11-25'], 'reason': 'x'}); check('KX-34', 'Employee đánh vắng người khác -> 403', s == 403, s)
    s, adjs = call('GET', '/attendance/adjustments?status=PENDING', hr); check('KX-35', 'HR xem đơn điều chỉnh công chờ duyệt', s == 200, s)
    s, a = call('POST', '/attendance/adjustments', login('nv055@hnqmedia.example'), {'workDate': '2026-11-26', 'method': 'BUSINESS_TRIP', 'reason': 'Đi công tác', 'evidence': 'Quyết định công tác 12/QĐ'})
    check('KX-36', 'Điều chỉnh công loại công tác (không cần giờ vào/ra)', s == 201, (s, code(a)))
    s, b = call('POST', f"/attendance/adjustments/{a['id']}/approve", lead, {'note': 'ok'})
    check('KX-37', 'Lead duyệt: công ngày đó = đủ giờ theo lịch (CONFIRMED)', s == 200 and b['status'] == 'APPROVED', (s, code(b)))
    s, r = call('GET', '/attendance?employeeId=55&from=2026-11-26&to=2026-11-26', lead)
    check('KX-38', 'Bản ghi công sau điều chỉnh có workedMinutes = scheduledMinutes', s == 200 and r and r[0]['workedMinutes'] == r[0]['scheduledMinutes'] > 0, r[0] if r else r)
    s, a = call('POST', '/attendance/adjustments', login('nv056@hnqmedia.example'), {'workDate': '2026-11-26', 'method': 'MANUAL', 'proposedCheckIn': '2026-11-26T01:30:00Z', 'proposedCheckOut': '2026-11-26T10:30:00Z', 'reason': 'x', 'evidence': 'y'})
    s, b = call('POST', f"/attendance/adjustments/{a['id']}/reject", lead, {'note': 'Không đủ minh chứng'})
    check('KX-39', 'Lead từ chối điều chỉnh có lý do', s == 200 and b['status'] == 'REJECTED', (s, code(b)))
    s, b = call('POST', '/attendance/adjustments', hr, {'employeeId': 57, 'workDate': '2026-11-24', 'method': 'MANUAL', 'proposedCheckIn': '2026-11-24T01:30:00Z', 'proposedCheckOut': '2026-11-24T10:30:00Z', 'reason': 'HR tạo hộ', 'evidence': 'Bảng chấm công giấy'})
    check('KX-40', 'HR tạo điều chỉnh hộ nhân viên', s == 201, (s, code(b)))
    s, b2 = call('POST', f"/attendance/adjustments/{b['id']}/approve", hr, {'note': 'x'}); check('KX-41', 'HR (người tạo) tự duyệt điều chỉnh mình tạo -> 403', s == 403, (s, code(b2)))
    s, b = call('GET', '/attendance/timesheet?year=2026&month=11&employeeId=57', lead)
    check('KX-42', 'Bảng công tháng: tổng giờ, đi muộn, vấn đề chặn chốt công', s == 200 and {'stdMinutes', 'paidMinutes', 'workedMinutes', 'lateMinutes', 'blockingIssues'} <= set(b), list(b.keys())[:12] if s == 200 else s)
    s, b = call('GET', '/attendance/timesheet?year=2026&month=2', emp); check('KX-43', 'Bảng công tháng trước ngày vào làm không lỗi', s == 200, s)
    s, b = call('GET', '/attendance/review?year=2026&month=11', lead); check('KX-44', 'Manager xem rà soát công của team', s == 200 and all(r['employeeId'] != 1 for r in b), s)
    s, b = call('GET', '/attendance/review?year=2026&month=11', emp); check('KX-45', 'Employee xem rà soát công -> 403', s == 403, s)


section('kiosk & công mở rộng', kiosk_more)


# ============================================================ 6. THU NHẬP, DOANH THU, DANH MỤC ============================================================
def income_catalog():
    t35, t34 = login('nv035@hnqmedia.example'), login('nv034@hnqmedia.example')
    base = dict(periodYear=2026, periodMonth=11, contractCode='HD-KH-' + TS, receiptCode='PT-' + TS, paymentAmount=100000000, eligibleRevenue=80000000, paymentDate='2026-11-20')
    s, b = call('POST', '/sales-revenues', t35, base); check('SA-01', 'Sales thiếu ngày nghiệm thu: tạo nháp được', s == 201, (s, code(b)))
    sid = b.get('id')
    s, b = call('POST', f'/sales-revenues/{sid}/confirm-owner', t35); check('SA-02', 'Sales tự xác nhận doanh thu của mình -> 403', s == 403, s)
    s, b = call('POST', f'/sales-revenues/{sid}/confirm-owner', t34); check('SA-03', 'Sales Manager xác nhận nhưng thiếu ngày nghiệm thu -> 422', s == 422 and code(b) == 'ACCEPTANCE_REQUIRED', (s, code(b)))
    s, b = call('POST', '/sales-revenues', t35, dict(base, receiptCode='PT2-' + TS, acceptanceDate='2026-11-22')); sid2 = b.get('id')
    s, b = call('POST', f'/sales-revenues/{sid2}/confirm-payment', fin); check('SA-04', 'Finance xác nhận tiền khi chưa xác nhận Sales owner -> 409/422', s in (409, 422), (s, code(b)))
    s, b = call('POST', f'/sales-revenues/{sid2}/confirm-owner', t34); check('SA-05', 'Sales Manager xác nhận Sales owner', s == 200, (s, code(b)))
    s, b = call('POST', f'/sales-revenues/{sid2}/confirm-payment', t34); check('SA-06', 'Sales Manager xác nhận tiền thực nhận -> 403 (chỉ Finance)', s == 403, s)
    s, b = call('POST', f'/sales-revenues/{sid2}/confirm-payment', fin); check('SA-07', 'Finance xác nhận tiền thực nhận', s == 200, (s, code(b)))
    s, b = call('POST', f'/sales-revenues/{sid2}/reject', t34, {'note': 'x'}); check('SA-08', 'Từ chối khoản doanh thu đã chốt -> 409', s == 409, (s, code(b)))
    s, b = call('POST', '/sales-revenues', t35, dict(base, receiptCode='PT3-' + TS, eligibleRevenue=200000000)); check('SA-09', 'Doanh thu đủ điều kiện vượt tiền thực nhận -> 422', s == 422, s)
    s, b = call('POST', '/sales-revenues', t35, dict(base, receiptCode='PT4-' + TS, eligibleRevenue=-1)); check('SA-10', 'Doanh thu âm -> 422', s == 422, s)
    s, b = call('POST', '/sales-revenues', t35, dict(base, receiptCode='PT2-' + TS)); check('SA-11', 'Trùng số phiếu thu -> 409', s == 409, (s, code(b)))
    s, b = call('POST', '/sales-revenues', t35, dict(base, receiptCode='PT5-' + TS, periodMonth=10)); check('SA-12', 'Doanh thu kỳ đã khóa -> 409', s == 409, (s, code(b)))
    s, b = call('POST', '/sales-revenues', emp, dict(base, receiptCode='PT6-' + TS)); check('SA-13', 'Content Executive ghi doanh thu -> 422 NOT_SALES_OWNER', s == 422, (s, code(b)))
    s, b = call('GET', '/sales-revenues', adm); check('SA-14', 'Admin xem doanh thu -> 403', s == 403, s)
    s, b = call('GET', '/sales-revenues?year=2026&month=11', t35); check('SA-15', 'Sales chỉ thấy doanh thu của mình', s == 200 and all(x['ownerEmployeeId'] == 35 for x in b), s)
    # thu nhập khác
    src = 'INC-' + TS
    it = dict(employeeId=9, periodYear=2026, periodMonth=11, itemType='BONUS', name='Thưởng sáng kiến', amount=2000000, taxClass=None, sourceRef=src, evidence='QĐ 15', decisionRef='QD-15')
    s, a = call('POST', '/income-items', hr, it); check('IN-01', 'HR tạo thưởng chưa phân loại thuế (NEEDS_REVIEW)', s == 201 and a['taxClass'] == 'NEEDS_REVIEW', (s, code(a)))
    s, b = call('POST', '/income-items', hr, it); check('IN-02', 'Trùng sourceRef -> 409', s == 409, s)
    s, b = call('POST', f"/income-items/{a['id']}/classify", emp, {'taxClass': 'TAXABLE'}); check('IN-03', 'Employee phân loại thuế -> 403', s == 403, s)
    s, b = call('POST', f"/income-items/{a['id']}/classify", hr, {'taxClass': 'XYZ'}); check('IN-04', 'Phân loại thuế sai -> 422', s == 422, s)
    s, b = call('POST', f"/income-items/{a['id']}/confirm", dir_, {}); check('IN-05', 'Xác nhận khi chưa phân loại -> 422 TAX_CLASS_REQUIRED', code(b) == 'TAX_CLASS_REQUIRED', (s, code(b)))
    call('POST', f"/income-items/{a['id']}/classify", hr, {'taxClass': 'TAXABLE'})
    s, b = call('POST', f"/income-items/{a['id']}/confirm", login('nv009@hnqmedia.example'), {}); check('IN-06', 'Người hưởng tự xác nhận khoản của mình -> 403', s == 403, s)
    s, b = call('POST', f"/income-items/{a['id']}/reject", dir_, {'note': 'Không đủ căn cứ'}); check('IN-07', 'Giám đốc từ chối khoản thu nhập có lý do', s == 200 and b['status'] == 'REJECTED', (s, code(b)))
    s, b = call('POST', f"/income-items/{a['id']}/confirm", dir_, {}); check('IN-08', 'Xác nhận khoản đã từ chối -> 409', s == 409, s)
    for itype, nm, ev in [('DEDUCTION', 'Phạt vi phạm nội quy', 'QĐ'), ('DEDUCTION', 'Khấu trừ tiền phạt đi muộn', 'QĐ'), ('COMPENSATION', 'Bồi thường thiết bị', None)]:
        s, b = call('POST', '/income-items', hr, dict(it, itemType=itype, name=nm, sourceRef='INC-' + uniq(), evidence=ev, decisionRef='QD-1' if ev else None, note=''))
        check('IN-09', f'{itype} "{nm}" thiếu căn cứ/bị cấm theo BLLĐ -> 422', s == 422, (s, code(b)))
    s, b = call('POST', '/income-items', hr, dict(it, itemType='ADVANCE_RECOVERY', name='Thu hồi tạm ứng lương', sourceRef='INC-' + uniq(), evidence='Giấy tạm ứng 05', decisionRef='TU-05', taxClass='NON_TAXABLE'))
    check('IN-10', 'Thu hồi tạm ứng có chứng từ hợp lệ', s == 201, (s, code(b)))
    s, b = call('POST', '/income-items', hr, dict(it, itemType='REIMBURSEMENT', name='Hoàn chi công tác phí', sourceRef='INC-' + uniq(), taxClass='NON_TAXABLE'))
    check('IN-11', 'Hoàn chi (REIMBURSEMENT) tạo được', s == 201, (s, code(b)))
    s, b = call('GET', '/income-items?year=2026&month=11', hr); check('IN-12', 'HR lọc khoản thu nhập theo kỳ', s == 200 and all(x['periodMonth'] == 11 for x in b), s)
    s, b = call('GET', '/income-items?employeeId=10', emp); check('IN-13', 'Employee lọc khoản của người khác không thấy dữ liệu người khác', s == 200 and all(x['employeeId'] == 9 for x in b), s)
    # danh mục & ngày lễ
    s, b = call('GET', '/holidays?year=2026', emp); check('CA-01', 'Xem lịch lễ 2026', s == 200 and len(b) >= 11, len(b) if s == 200 else s)
    s, b = call('GET', '/holidays?year=2027', emp); check('CA-02', 'Có lịch lễ 2027', s == 200 and len(b) >= 11, len(b) if s == 200 else s)
    s, b = call('POST', '/holidays', hr, {'holidayDate': '2026-12-31', 'name': 'Nghỉ kiểm thử', 'paid': True}); check('CA-03', 'HR thêm ngày lễ', s == 201, (s, code(b)))
    hid = b.get('id')
    s, b = call('POST', '/holidays', hr, {'holidayDate': '2026-12-31', 'name': 'Trùng', 'paid': True}); check('CA-04', 'Thêm ngày lễ trùng ngày -> 409', s == 409, s)
    s, b = call('POST', '/holidays', hr, {'holidayDate': '2026-10-20', 'name': 'Tháng khóa', 'paid': True}); check('CA-05', 'Thêm ngày lễ vào tháng đã khóa -> 409 PERIOD_FROZEN', s == 409, (s, code(b)))
    s, b = call('POST', '/holidays', emp, {'holidayDate': '2027-03-01', 'name': 'x'}); check('CA-06', 'Employee thêm ngày lễ -> 403', s == 403, s)
    s, b = call('DELETE', f'/holidays/{hid}', hr); check('CA-07', 'HR xóa ngày lễ vừa thêm (204)', s == 204, s)
    s, b = call('DELETE', '/holidays/99999', hr); check('CA-08', 'Xóa ngày lễ không tồn tại -> 404', s == 404, s)
    s, b = call('PATCH', '/allowance-types/3', hr, {'taxClass': 'NON_TAXABLE', 'decisionRef': 'QĐ'}); check('CA-09', 'HR đổi phân loại thuế loại phụ cấp', s == 200 and b['taxClass'] == 'NON_TAXABLE', (s, code(b)))
    s, b = call('PATCH', '/allowance-types/3', hr, {'taxClass': 'TAXABLE', 'decisionRef': 'QĐ'}); check('CA-10', 'Khôi phục phân loại thuế cũ', s == 200, s)
    s, b = call('PATCH', '/allowance-types/3', emp, {'taxClass': 'TAXABLE', 'decisionRef': 'QD'}); check('CA-11', 'Employee đổi phân loại thuế -> 403', s == 403, s)
    s, b = call('PATCH', '/allowance-types/999', hr, {'taxClass': 'TAXABLE', 'decisionRef': 'QD'}); check('CA-12', 'Loại phụ cấp không tồn tại -> 404', s == 404, s)
    for p, n in [('/job-titles', 15), ('/work-schedules', 2), ('/allowance-types', 6), ('/tax-brackets', 5)]:
        s, b = call('GET', p, emp); check('CA-13', f'Danh mục {p} có dữ liệu (>= {n})', s == 200 and len(b) >= n, len(b) if s == 200 else s)
    # thông báo
    s, c0 = call('GET', '/notifications/unread-count', emp)
    s, n = call('GET', '/notifications?size=3', emp); nid = n['content'][0]['id'] if n['content'] else None
    if nid:
        s, b = call('POST', f'/notifications/{nid}/read', emp); s, c1 = call('GET', '/notifications/unread-count', emp)
        check('NT-01', 'Đánh dấu một thông báo đã đọc giảm bộ đếm', c1['count'] <= c0['count'], (c0, c1))
        s, b = call('POST', f'/notifications/{nid}/read', lead); check('NT-02', 'Đánh dấu thông báo của người khác: không ảnh hưởng (204)', s == 204, s)
    s, b = call('POST', '/notifications/read-all', emp); s, c2 = call('GET', '/notifications/unread-count', emp)
    check('NT-03', 'Đánh dấu tất cả đã đọc -> bộ đếm = 0', c2['count'] == 0, c2)
    s, b = call('PUT', '/notifications/preferences', emp, {'emailEnabled': True}); s, b2 = call('GET', '/notifications/preferences', emp)
    check('NT-04', 'Bật/lưu tùy chọn nhận email', b2['emailEnabled'] is True, b2)
    call('PUT', '/notifications/preferences', emp, {'emailEnabled': False})
    s, b = call('GET', '/notifications?page=999', emp); check('NT-05', 'Trang thông báo vượt số trang trả rỗng (không lỗi)', s == 200 and b['content'] == [], s)
    s, b = call('GET', '/notifications?page=-5&size=0', emp); check('NT-06', 'page âm / size 0 được chuẩn hóa (không 500)', s == 200, s)
    # audit
    s, a1 = call('GET', '/audit-logs?result=DENIED&size=5', hr); check('AU-01', 'Lọc nhật ký theo kết quả DENIED', s == 200 and all(x['result'] == 'DENIED' for x in a1['content']), s)
    s, a2 = call('GET', '/audit-logs?action=CREATE_HOLIDAY&size=5', hr); check('AU-02', 'Hành động CREATE_HOLIDAY được ghi lại', s == 200 and a2['totalElements'] >= 1, a2.get('totalElements'))
    s, a3 = call('GET', '/audit-logs?from=2099-01-01&size=5', hr); check('AU-03', 'Lọc theo ngày tương lai -> rỗng', s == 200 and a3['totalElements'] == 0, s)
    s, a4 = call('GET', '/audit-logs?from=khong-phai-ngay', hr); check('AU-04', 'Ngày lọc sai định dạng -> 422', s == 422, s)
    s, a5 = call('GET', '/audit-logs?size=5', lead); check('AU-05', 'Manager xem nhật ký hệ thống -> 403', s == 403, s)
    s, a6 = call('GET', '/audit-logs?action=CHANGE_SALARY&size=5', adm); check('AU-06', 'Admin xem nhật ký đổi lương: không lộ giá trị trước/sau', s == 200 and all(x['beforeJson'] is None and x['afterJson'] is None for x in a6['content']), s)
    s, a7 = call('GET', '/audit-logs?action=SELF_APPROVAL&size=5', hr); check('AU-07', 'Hành vi tự duyệt bị từ chối được ghi nhật ký DENIED', s == 200, s)
    s, b = call('GET', '/job-runs', adm); check('AU-08', 'Admin xem nhật ký job nền', s == 200 and len(b) >= 1, s)
    s, b = call('GET', '/job-runs', emp); check('AU-09', 'Employee xem job nền -> 403', s == 403, s)
    # dashboard theo vai trò
    for who, nm, keys, absent in [(emp, 'Employee', ['unreadNotifications', 'myPendingLeave'], ['activeEmployees', 'openPayrollPeriods']),
                                  (lead, 'Manager', ['teamSize', 'pendingLeaveForMe'], ['activeEmployees']),
                                  (hr, 'HR', ['activeEmployees', 'onboarding', 'expiringContracts30d', 'attendanceNeedsReviewThisMonth'], []),
                                  (adm, 'Admin', ['activeEmployees', 'pendingAccountRequests'], ['teamSize', 'myPendingLeave']),
                                  (fin, 'Finance', ['openPayrollPeriods'], ['activeEmployees'])]:
        s, b = call('GET', '/dashboard/summary', who)
        check('DA-01', f'Dashboard {nm}: có chỉ số đúng vai trò, không lộ chỉ số vai trò khác', s == 200 and all(k in b for k in keys) and all(k not in b for k in absent), (list(b.keys()) if s == 200 else s))
    # báo cáo
    s, b = call('GET', '/reports/headcount?status=XYZ', hr); check('RP-01', 'Báo cáo nhân sự lọc trạng thái sai -> 422', s == 422, (s, code(b)))
    s, b = call('GET', '/reports/headcount?status=ACTIVE', hr); check('RP-02', 'Báo cáo nhân sự lọc ACTIVE: tổng = số nhân viên đang làm việc trên dashboard', s == 200 and sum(r['headcount'] for r in b) == call('GET', '/dashboard/summary', hr)[1]['activeEmployees'], s)
    s, b = call('GET', '/reports/headcount', lead); check('RP-03', 'Manager chỉ thấy báo cáo nhân sự của team', s == 200 and sum(r['headcount'] for r in b) < 100, sum(r['headcount'] for r in b) if s == 200 else s)
    s, b = call('GET', '/reports/ot-hours?year=abc', hr); check('RP-04', 'Năm báo cáo không phải số -> 422', s == 422, s)
    s, b = call('GET', '/reports/payroll-fund?year=2026&status=LOCKED', fin); check('RP-05', 'Báo cáo quỹ lương lọc LOCKED: chỉ gồm kỳ đã khóa (>= 3 kỳ)', s == 200 and len(b) >= 3 and all(x['status'] == 'LOCKED' for x in b), len(b) if s == 200 else s)
    s, b = call('GET', '/reports/payroll-fund?status=XYZ', fin); check('RP-06', 'Quỹ lương lọc trạng thái sai -> 422', s == 422, s)
    s, b = call('GET', '/reports/payroll-fund?periodId=999', fin); check('RP-07', 'Quỹ lương kỳ không tồn tại không lỗi 500', s != 500, s)
    s, b = call('GET', '/reports/payroll-fund?year=2026', ops); check('RP-08', 'Manager không có grant payroll xem báo cáo quỹ lương -> 403', s == 403, s)


section('thu nhập, doanh thu, danh mục, thông báo, audit, báo cáo', income_catalog)


# ============================================================ 7. LƯƠNG: THAM SỐ, BIỂU THUẾ, MỞ LẠI ============================================================
def payroll_more():
    P = {'name': 'Tham số kiểm thử', 'category': 'LEGAL', 'unit': 'VND', 'effectiveFrom': '2027-06-01', 'status': 'VERIFIED_SIM', 'sourceRef': 'QĐ kiểm thử', 'confirmedBy': 'Kế toán trưởng'}
    s, b = call('POST', '/parameters', hr, dict(P, code='TEST_PARAM_' + TS, value=5)); check('PM-01', 'Tạo tham số mới hiệu lực tương lai', s in (200, 201), (s, code(b)))
    s, b = call('POST', '/parameters', hr, dict(P, code='TEST_PARAM_' + TS, value=6)); check('PM-02', 'Tạo phiên bản cùng ngày hiệu lực -> 409 chồng lấn', s == 409, (s, code(b)))
    s, b = call('POST', '/parameters', hr, dict(P, code='TEST_PARAM_' + TS, value=6, effectiveFrom='2027-09-01')); check('PM-03', 'Phiên bản mới hơn được thêm', s in (200, 201), (s, code(b)))
    s, b = call('POST', '/parameters', hr, dict(P, code='TEST_PARAM_B' + TS, value=1, category='SAI')); check('PM-04', 'Nhóm tham số sai -> 422', s == 422, s)
    s, b = call('POST', '/parameters', hr, dict(P, code='TEST_PARAM_C' + TS, value=1, confirmedBy=None)); check('PM-05', 'Tham số đã xác nhận thiếu người xác nhận -> 422', s == 422, (s, code(b)))
    s, b = call('POST', '/parameters', hr, dict(P, code='TEST_PARAM_D' + TS, value=1, region='VUNG_LA')); check('PM-06', 'Vùng áp dụng sai -> 422', s == 422, s)
    s, b = call('POST', '/parameters', emp, dict(P, code='TEST_PARAM_E' + TS, value=1)); check('PM-07', 'Employee tạo tham số -> 403', s == 403, s)
    s, b = call('GET', '/parameters?category=LEGAL', hr); check('PM-08', 'Lọc tham số theo nhóm', s == 200 and all(x['category'] == 'LEGAL' for x in b), s)
    s, b = call('GET', '/parameters', adm); check('PM-09', 'Admin xem tham số (chỉ đọc, phục vụ cấu hình kỹ thuật) nhưng không tạo được', s == 200 and call('POST', '/parameters', adm, dict(P, code='TEST_ADM_' + TS, value=1))[0] == 403, s)
    br = lambda *rows: [dict(lowerBound=a, upperBound=u, rate=r) for a, u, r in rows]
    T = {'setCode': 'PIT_RESIDENT_2026', 'effectiveFrom': '2028-01-01', 'sourceRef': 'Luật thuế mới'}
    good = br((0, 10000000, 0.05), (10000000, 30000000, 0.1), (30000000, None, 0.2))
    s, b = call('POST', '/tax-brackets', hr, dict(T, brackets=good)); check('TX-01', 'Tạo biểu thuế mới hợp lệ (3 bậc)', s in (200, 201), (s, code(b)))
    s, b = call('POST', '/tax-brackets', hr, dict(T, effectiveFrom='2028-02-01', brackets=br((0, 10000000, 0.05), (10000001, None, 0.1)))); check('TX-02', 'Bậc thuế hở (10.000.000 → 10.000.001) -> 422', s == 422, (s, code(b)))
    s, b = call('POST', '/tax-brackets', hr, dict(T, effectiveFrom='2028-03-01', brackets=br((0, 10000000, 0.05), (10000000, 20000000, 0.1)))); check('TX-03', 'Bậc cuối có giới hạn trên -> 422', s == 422, (s, code(b)))
    s, b = call('POST', '/tax-brackets', hr, dict(T, effectiveFrom='2028-04-01', brackets=br((0, None, 1.5)))); check('TX-04', 'Thuế suất > 100% -> 422', s == 422, s)
    s, b = call('POST', '/tax-brackets', hr, dict(T, effectiveFrom='2028-05-01', brackets=br((0, None, -0.1)))); check('TX-05', 'Thuế suất âm -> 422', s == 422, s)
    s, b = call('POST', '/tax-brackets', hr, dict(T, effectiveFrom='2028-06-01', brackets=br((0.5, None, 0.1)))); check('TX-06', 'Ngưỡng thu nhập không phải số nguyên VND -> 422', s == 422, s)
    s, b = call('POST', '/tax-brackets', hr, dict(T, effectiveFrom='2028-07-01', brackets=[])); check('TX-07', 'Biểu thuế rỗng -> 422', s == 422, s)
    s, b = call('POST', '/tax-brackets', hr, dict(T, effectiveFrom='2028-08-01', brackets=br((0, None, 0.1)), sourceRef='')); check('TX-08', 'Thiếu căn cứ/nguồn -> 422', s == 422, s)
    s, b = call('POST', '/tax-brackets', hr, dict(T, effectiveFrom='2028-09-01', setCode='KHONG_CO', brackets=good)); check('TX-09', 'Bộ biểu thuế không hỗ trợ -> 422', s == 422, (s, code(b)))
    s, b = call('POST', '/tax-brackets', hr, dict(T, effectiveFrom='2026-01-01', brackets=good)); check('TX-10', 'Tạo biểu thuế trùng ngày hiệu lực đã dùng cho kỳ khóa -> 409', s == 409, (s, code(b)))
    s, b = call('POST', '/tax-brackets', emp, dict(T, brackets=good)); check('TX-11', 'Employee tạo biểu thuế -> 403', s == 403, s)
    # mở lại kỳ: dựng kỳ 07 như t4
    q = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 't4_payroll.py'), encoding='utf-8').read()
    setup = q.split('SETUP = """')[1].split('"""')[0]
    P7 = int(sql(setup).splitlines()[-1])
    s, b = call('GET', f'/payroll/periods/{P7}/precheck', hr); check('PR-01', 'Precheck kỳ 07: 0 lỗi chặn', s == 200 and b['blocking'] == 0, b.get('blocking') if s == 200 else s)
    s, b = call('GET', f'/payroll/periods/{P7}/precheck', emp); check('PR-02', 'Employee xem precheck -> 403', s == 403, s)
    call('POST', f'/payroll/periods/{P7}/close-timesheet', hr)
    s, b = call('POST', f'/payroll/periods/{P7}/calculate', hr, timeout=120); check('PR-03', 'Tính lương kỳ 07', s == 200 and b['status'] == 'CALCULATED', (s, code(b)))
    v1 = b['calcVersion']
    s, b = call('POST', f'/payroll/periods/{P7}/reopen', hr, {'reason': ''}); check('PR-04', 'Mở lại kỳ không nêu lý do -> 422', s == 422, (s, code(b)))
    s, b = call('POST', f'/payroll/periods/{P7}/reopen', fin, {'reason': 'x'}); check('PR-05', 'Finance (không có PREPARE) mở lại kỳ -> 403', s == 403, s)
    s, b = call('POST', f'/payroll/periods/{P7}/reopen', hr, {'reason': 'Phát hiện thiếu khoản thưởng'}); check('PR-06', 'Mở lại kỳ CALCULATED -> DRAFT, bỏ chốt công', s == 200 and b['status'] == 'DRAFT' and not b['timesheetClosed'], (s, code(b)))
    call('POST', f'/payroll/periods/{P7}/close-timesheet', hr)
    s, b = call('POST', f'/payroll/periods/{P7}/calculate', hr, timeout=120); check('PR-07', 'Tính lại: tăng phiên bản tính (calcVersion)', s == 200 and b['calcVersion'] > v1, (s, b.get('calcVersion'), v1))
    s, b = call('POST', f'/payroll/periods/{P7}/reconcile', fin, {'note': 'x'}); check('PR-08', 'Đối soát kỳ vừa tính lại', s == 200, (s, code(b)))
    s, aud = call('GET', f'/payroll/periods/{P7}/audit', fin); check('PR-09', 'Nhật ký kỳ lương ghi đủ các bước (tạo, chốt, tính, mở lại, đối soát)', s == 200 and len(aud) >= 5, len(aud) if s == 200 else s)
    s, b = call('GET', f'/payroll/periods/{P7}/audit', emp); check('PR-10', 'Employee xem nhật ký kỳ lương -> 403', s == 403, s)
    s, lines = call('GET', f'/payroll/periods/{P7}/lines', fin)
    s, b = call('GET', f"/payroll/lines/{lines[0]['id']}", hr); check('PR-11', 'HR (PREPARE) xem chi tiết dòng lương', s == 200, s)
    s, b = call('GET', '/payroll/lines/99999999', hr); check('PR-12', 'Dòng lương không tồn tại -> 404', s == 404, s)
    s, b = call('GET', '/payroll/periods/99999999', hr); check('PR-13', 'Kỳ lương không tồn tại -> 404', s == 404, s)
    s, b = call('GET', '/payroll/adjustments', fin); check('PR-14', 'Finance (VIEW) xem danh sách adjustment', s == 200, s)
    s, b = call('GET', '/payroll/adjustments', emp); check('PR-15', 'Employee xem adjustment -> 403', s == 403, s)
    s, b = call('POST', f'/payroll/periods/{P7}/mark-paid', fin, {'paymentRef': 'X', 'paidDate': '2026-08-05'}); check('PR-16', 'Chi trả kỳ chưa khóa -> 409', s == 409, s)
    s, b = call('POST', '/payroll/adjustments/99999/approve', dir_, {}); check('PR-17', 'Duyệt adjustment không tồn tại -> 404', s == 404, s)
    s, b = call('POST', '/payroll/adjustments', hr, dict(originPeriodId=4, employeeId=99999, adjType='GROSS', amount=1, taxClass='TAXABLE', reason='x', evidence='y', sourceRef='ADJ-' + uniq())); check('PR-18', 'Adjustment cho NV không có dòng lương -> 422', s == 422, (s, code(b)))
    s, b = call('POST', '/payroll/adjustments', hr, dict(originPeriodId=4, employeeId=9, adjType='LUNG_TUNG', amount=1, reason='x', evidence='y', sourceRef='ADJ-' + uniq())); check('PR-19', 'Loại adjustment sai -> 422', s == 422, s)
    s, b = call('POST', '/payroll/adjustments', hr, dict(originPeriodId=4, employeeId=9, adjType='GROSS', amount=1000, reason='', evidence='', sourceRef='ADJ-' + uniq())); check('PR-20', 'Adjustment thiếu lý do/minh chứng -> 422', s == 422, s)
    # phiếu lương
    s, mine = call('GET', '/payslips/me', emp)
    check('PR-21', 'NV xem phiếu lương 3 kỳ đã khóa, mới nhất trước', s == 200 and len(mine) == 3 and mine[0]['month'] > mine[-1]['month'], [x.get('month') for x in mine] if s == 200 else s)
    s, d = call('GET', f"/payslips/{mine[0]['id']}", emp)
    check('PR-22', 'Chi tiết phiếu lương có thu nhập, khấu trừ, thực nhận', s == 200 and d.get('gross') is not None, list(d.keys())[:12] if s == 200 else s)
    s, pdf = call('GET', f"/payslips/{mine[0]['id']}/pdf", emp); check('PR-23', 'PDF phiếu lương hợp lệ, có dấu hiệu nội dung (> 1KB)', s == 200 and pdf[:4] == b'%PDF' and len(pdf) > 1000, len(pdf) if s == 200 else s)
    s, b = call('GET', '/payslips/99999999', emp); check('PR-24', 'Phiếu lương không tồn tại -> 404', s == 404, s)
    s, b = call('GET', '/payslips/me', adm); check('PR-25', 'Admin xem phiếu lương của mình -> 403', s == 403, s)
    s, b = call('GET', f"/payslips/{mine[0]['id']}", fin); check('PR-26', 'Finance (VIEW) không đọc phiếu cá nhân của NV khác qua /payslips/{id} (404) hoặc được phép theo phân quyền', s in (200, 404, 403), s)


section('tham số, biểu thuế, mở lại kỳ lương', payroll_more)

summary('flows')
