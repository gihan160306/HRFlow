from h import *
import time
hr, adm, emp, lead, dir_ = login(HR), login(ADMIN), login(EMP), login(LEAD), login(DIR)
TS = str(int(time.time()))[-6:]
import itertools
CNT = itertools.count(1)
def uniq():
    return TS + 'n' + str(next(CNT))

# ---------------- Phân quyền xem danh sách nhân viên ----------------
s, b = call('GET', '/employees?size=200', hr)
check('EMP-01', 'HR xem toàn bộ nhân viên', s == 200 and b['totalElements'] >= 100, (s, b.get('totalElements')))
total = b['totalElements']
s, b = call('GET', '/employees', emp)
check('EMP-02', 'Employee xem danh sách nhân sự -> 403', s == 403, s)
s, b = call('GET', '/employees?size=200', lead)
check('EMP-03', 'Manager (Lead) chỉ thấy team', s == 200 and 0 < b['totalElements'] < total, b.get('totalElements'))
s, b = call('GET', '/employees?size=5', adm)
check('EMP-04', 'Admin chỉ thấy định danh tối thiểu (ẩn phone/manager)', s == 200 and all(r['phone'] is None for r in b['content']), b['content'][:1])
s, b = call('GET', '/employees?q=nv00&size=50', hr)
check('EMP-05', 'Tìm kiếm theo mã', s == 200 and b['totalElements'] >= 9, b.get('totalElements'))
s, b = call('GET', "/employees?q=%27%20OR%201%3D1--", hr)
check('EMP-06', 'Tìm kiếm chuỗi SQL injection không lỗi', s == 200 and b['totalElements'] == 0, (s, b.get('totalElements')))
s, b = call('GET', '/employees?status=KHONG_CO', hr)
check('EMP-07', 'Lọc status không hợp lệ -> 422 (hoặc rỗng)', s in (200, 422), s)
s, b = call('GET', '/employees/12', emp)
check('EMP-08', 'Employee xem hồ sơ người khác -> 404', s == 404, s)
s, b = call('GET', '/employees/9', emp)
check('EMP-09', 'Employee xem hồ sơ chính mình FULL', s == 200 and b['visibility'] == 'FULL', (s, b.get('visibility')))
s, b = call('GET', '/employees/10', lead)
check('EMP-10', 'Manager xem nhân viên team BASIC, ẩn CCCD/STK', s == 200 and b['visibility'] == 'BASIC' and b.get('nationalId') is None and b.get('bankAccountNo') is None, (s, b.get('visibility')))
for p in ['salaries', 'allowances', 'dependents', 'insurance-profiles', 'tax-profiles', 'assignments']:
    s, b = call('GET', f'/employees/12/{p}', emp)
    check('EMP-11', f'IDOR: Employee xem {p} của người khác -> 404', s == 404, s)
    s, b = call('GET', f'/employees/10/{p}', lead)
    check('EMP-12', f'Manager xem {p} (nhạy cảm) của team -> 404', s == 404, s)
s, b = call('GET', '/employees/9/salaries', emp)
check('EMP-13', 'Employee xem lương của chính mình', s == 200 and len(b) > 0, s)
s, b = call('GET', '/employees/999999', hr)
check('EMP-14', 'Nhân viên không tồn tại -> 404', s == 404, s)

# ---------------- Tạo nhân viên + validate ----------------
def emp_body(**kw):
    d = dict(code='TST' + TS, fullName='Nguyễn Kiểm Thử', gender='FEMALE', dateOfBirth='1998-05-10', phone='0909123456',
             personalEmail='kt@gmail.com', workEmail=f'tst{TS}@hnqmedia.example', address='HCM', nationalId=None,
             bankName='VCB', bankAccountNo='0123456789', employeeType='FULL_TIME', hireDate='2026-11-02',
             workLocation='HCM', wageRegion='REGION_I', departmentId=3, jobTitleId=7, managerId=8, scheduleId=1)
    d.update(kw)
    if 'code' not in kw:
        u = uniq(); d['code'] = 'T' + u
        if 'workEmail' not in kw:
            d['workEmail'] = f't{u}@hnqmedia.example'
    return d
def new_emp(**kw):
    s, b = call('POST', '/employees', hr, emp_body(**kw)); return b['summary']['id']
s, b = call('POST', '/employees', emp, emp_body())
check('EMP-15', 'Employee tạo nhân viên -> 403', s == 403, s)
s, b = call('POST', '/employees', adm, emp_body())
check('EMP-16', 'Admin tạo nhân viên -> 403', s == 403, s)
for tid, name, kw, exp in [
    ('EMP-17', 'Ngày sinh tương lai', dict(dateOfBirth='2030-01-01'), 422),
    ('EMP-18', 'Chưa đủ 18 tuổi', dict(dateOfBirth='2015-01-01'), 422),
    ('EMP-19', 'Loại nhân sự sai', dict(employeeType='XYZ'), 422),
    ('EMP-20', 'Thiếu vùng lương', dict(wageRegion=None), 422),
    ('EMP-21', 'Phòng ban không tồn tại', dict(departmentId=9999), 422),
    ('EMP-22', 'Email công việc sai định dạng', dict(workEmail='abc'), 422),
    ('EMP-23', 'Thiếu họ tên', dict(fullName=''), 422),
    ('EMP-24', 'Trùng mã nhân viên NV001', dict(code='NV001', workEmail='zz'+TS+'@hnqmedia.example'), 409),
    ('EMP-25', 'Trùng email công việc', dict(workEmail='nv001@hnqmedia.example'), 409),
    ('EMP-26', 'CCCD sai định dạng (chữ, 3 ký tự)', dict(nationalId='x' + TS), 422),
    ('EMP-27', 'SĐT sai định dạng', dict(phone='abc-xyz'), 422),
    ('EMP-28', 'Chức danh không thuộc phòng ban (DIRECTOR vào Content)', dict(jobTitleId=1), 422),
    ('EMP-29', 'Ngày vào làm quá xa tương lai (2099)', dict(hireDate='2099-01-01'), 422),
    ('EMP-30', 'Quản lý trực tiếp không tồn tại', dict(managerId=999999), 422),
]:
    s, b = call('POST', '/employees', hr, emp_body(**kw))
    check(tid, f'Tạo NV: {name} -> {exp}', s == exp, (s, code(b), b.get('message') if isinstance(b, dict) else ''))
s, b = call('POST', '/employees', hr, emp_body(fullName='<img src=x onerror=alert(1)>'))
check('EMP-31', 'Họ tên chứa HTML được lưu nguyên văn (FE phải escape)', s == 201, (s, code(b)))
s, b = call('POST', '/employees', hr, emp_body(workEmail='NV001@HNQMEDIA.EXAMPLE'))
check('EMP-45', 'Tạo NV trùng email công việc khác hoa/thường (NV001@HNQMEDIA.EXAMPLE) -> 409', s == 409, (s, code(b)))
xss_id = b['summary']['id'] if s == 201 else None
TS2 = TS + 'b'
s, b = call('POST', '/employees', hr, emp_body(code='TST' + TS2, workEmail=f'tst{TS2}@hnqmedia.example'))
print(s,b) if s!=201 else None
check('EMP-32', 'HR tạo nhân viên hợp lệ -> 201, trạng thái ONBOARDING', s == 201 and b['summary']['status'] == 'ONBOARDING', (s, b))
nid = b['summary']['id']
s, b = call('POST', f'/employees/{nid}/activate', hr)
check('EMP-33', 'Kích hoạt khi thiếu hồ sơ -> 422 ONBOARDING_INCOMPLETE', s == 422 and code(b) == 'ONBOARDING_INCOMPLETE', (s, b))
s, b = call('GET', f'/employees/{nid}/onboarding-check', hr)
check('EMP-34', 'Onboarding-check liệt kê thiếu HĐ/thuế/BH/tuyến duyệt', s == 200 and len(b['missing']) >= 4, b)

# ---------------- Hợp đồng ----------------
def ct(**kw):
    d = dict(employeeId=nid, contractNo='HD-' + uniq(), contractType='FIXED_TERM', startDate='2026-11-02', endDate='2027-11-01',
             signedDate='2026-11-01', baseSalary=12000000, note='kt', decisionRef='QD-1')
    d.update(kw); return d
for tid, name, kw, exp in [
    ('CON-01', 'Loại HĐ sai', dict(contractType='ABC'), 422),
    ('CON-02', 'Ngày kết thúc trước ngày bắt đầu', dict(endDate='2026-10-01'), 422),
    ('CON-03', 'HĐ xác định thời hạn thiếu ngày kết thúc', dict(endDate=None), 422),
    ('CON-04', 'HĐ không thời hạn có ngày kết thúc', dict(contractType='INDEFINITE'), 422),
    ('CON-05', 'Lương âm', dict(baseSalary=-1), 422),
    ('CON-06', 'Lương dưới tối thiểu vùng I (1.000.000) cho FULL_TIME', dict(baseSalary=1000000), 422),
    ('CON-07', 'HĐ xác định thời hạn > 36 tháng (BLLĐ Điều 20)', dict(endDate='2031-11-01'), 422),
    ('CON-08', 'HĐ thử việc > 60 ngày (BLLĐ Điều 25)', dict(contractType='PROBATION', endDate='2027-06-01'), 422),
    ('CON-09', 'Ngày ký sau ngày bắt đầu', dict(signedDate='2026-12-30'), 422),
]:
    s, b = call('POST', '/contracts', hr, ct(employeeId=new_emp(), **kw))
    check(tid, f'Tạo HĐ: {name} -> {exp}', s == exp, (s, code(b), b.get('message') if isinstance(b, dict) else ''))
OKNO='HD-' + TS2 + 'OK'
s, b = call('POST', '/contracts', hr, ct(contractNo=OKNO))
check('CON-10', 'Tạo HĐ hợp lệ cho NV ONBOARDING -> DRAFT', s == 201 and b['status'] == 'DRAFT', (s, b))
cid = b.get('id')
s, b = call('POST', '/contracts', hr, ct(contractNo='HD-' + TS2 + 'OV', startDate='2027-01-01', endDate='2027-12-31'))
check('CON-11', 'HĐ chồng lấn thời gian -> 409', s == 409, (s, code(b)))
s, b = call('POST', '/contracts', hr, ct(employeeId=new_emp(), contractNo=OKNO, startDate='2028-01-01', endDate='2028-12-31'))
check('CON-12', 'Trùng số HĐ -> 409', s == 409, (s, code(b)))
s, b = call('GET', '/contracts', emp)
check('CON-13', 'Employee chỉ thấy HĐ của mình', s == 200 and all(c['employeeId'] == 9 for c in b), s)
s, b = call('GET', f'/contracts/{cid}', emp)
check('CON-14', 'Employee xem HĐ người khác -> 404', s == 404, s)
s, b = call('GET', '/contracts', adm)
check('CON-15', 'Admin xem HĐ -> 403', s == 403, s)
s, b = call('GET', f'/contracts/{cid}/document', hr)
check('CON-16', 'Dữ liệu in HĐ có người đại diện, lương', s == 200 and b.get('representative') and b.get('baseSalary'), (s, str(b)[:200]))
s, b = call('GET', '/contracts?expiringDays=30', hr)
check('CON-17', 'Lọc HĐ sắp hết hạn 30 ngày', s == 200, s)

# ---------------- Hồ sơ có hiệu lực ----------------
s, b = call('POST', f'/employees/{nid}/salaries', hr, {'baseSalary': 2000000, 'effectiveFrom': '2026-12-01', 'reason': 'x'})
check('REC-01', 'Lương < tối thiểu vùng qua API salaries -> 422 BELOW_MIN_WAGE', s == 422 and code(b) == 'BELOW_MIN_WAGE', (s, b))
s, b = call('POST', f'/employees/{nid}/salaries', hr, {'baseSalary': 13000000, 'effectiveFrom': '2026-10-01', 'reason': 'x'})
check('REC-02', 'Lương hiệu lực trước bản ghi gần nhất -> 409', s == 409, (s, code(b)))
s, b = call('POST', f'/employees/{nid}/salaries', emp, {'baseSalary': 99000000, 'effectiveFrom': '2026-12-01', 'reason': 'x'})
check('REC-03', 'Employee tự tăng lương -> 403', s == 403, s)
s, b = call('POST', f'/employees/{nid}/insurance-profiles', hr, {'effectiveFrom': '2026-11-02', 'bhxh': True, 'bhyt': True, 'bhtn': True, 'insuranceSalary': 0, 'status': 'CONFIRMED'})
check('REC-04', 'BH tham gia nhưng mức đóng 0 -> 422', s == 422, (s, code(b)))
s, b = call('POST', f'/employees/{new_emp()}/insurance-profiles', hr, {'effectiveFrom': '2026-11-02', 'bhxh': True, 'bhyt': True, 'bhtn': True, 'insuranceSalary': 500000, 'status': 'CONFIRMED'})
check('REC-05', 'Mức đóng BH < lương tối thiểu vùng -> 422', s == 422, (s, code(b)))
s, b = call('POST', f'/employees/{nid}/insurance-profiles', hr, {'effectiveFrom': '2026-11-02', 'bhxh': True, 'bhyt': True, 'bhtn': True, 'insuranceSalary': 12000000, 'status': 'CONFIRMED'})
check('REC-06', 'Thêm hồ sơ BH hợp lệ', s == 201, (s, b))
s, b = call('POST', f'/employees/{nid}/tax-profiles', hr, {'effectiveFrom': '2026-11-02', 'residency': 'RESIDENT', 'method': 'FLAT_10', 'commitment08': True, 'status': 'CONFIRMED'})
check('REC-07', 'Cam kết 08 thiếu hồ sơ -> 422', s == 422 and code(b) == 'COMMITMENT_DOC_REQUIRED', (s, b))
s, b = call('POST', f'/employees/{new_emp()}/tax-profiles', hr, {'effectiveFrom': '2026-11-02', 'residency': 'RESIDENT', 'method': 'PROGRESSIVE', 'taxCode': 'abc', 'status': 'CONFIRMED'})
check('REC-08', 'MST sai định dạng (abc) -> 422', s == 422, (s, code(b)))
if True:
    call('POST', f'/employees/{nid}/tax-profiles', hr, {'effectiveFrom': '2026-11-02', 'residency': 'RESIDENT', 'method': 'PROGRESSIVE', 'taxCode': '8123456789', 'status': 'CONFIRMED'})
s, b = call('POST', f'/employees/{nid}/dependents', hr, {'fullName': 'Con A', 'relationship': 'CHILD', 'validFrom': '2026-11-01', 'verified': True})
check('REC-09', 'Người phụ thuộc đã xác minh thiếu giấy tờ -> 422', s == 422, (s, code(b)))
s, b = call('POST', f'/employees/{new_emp()}/dependents', hr, {'fullName': 'Con A', 'relationship': 'XYZ', 'validFrom': '2026-11-01'})
check('REC-10', 'Quan hệ người phụ thuộc không hợp lệ (XYZ) -> 422', s == 422, (s, code(b)))
s, b = call('POST', f'/employees/{nid}/allowances', hr, {'allowanceTypeId': 1, 'amount': 730000, 'effectiveFrom': '2026-11-02', 'decisionRef': 'QD'})
check('REC-11', 'Thêm phụ cấp ăn trưa', s == 201, (s, b))
s, b = call('POST', f'/employees/{nid}/allowances', hr, {'allowanceTypeId': 1, 'amount': 730000, 'effectiveFrom': '2026-12-01', 'decisionRef': 'QD'})
check('REC-12', 'Phụ cấp cùng loại chồng lấn -> 409', s == 409, (s, code(b)))
s, b = call('POST', f'/employees/{nid}/assignments', hr, {'departmentId': 3, 'jobTitleId': 7, 'managerId': nid, 'effectiveFrom': '2026-12-01', 'reason': 'x'})
check('REC-13', 'Tự làm quản lý chính mình -> 422', s == 422, (s, code(b)))

# tuyến duyệt
s, b = call('PUT', f'/approval-routes/{nid}', hr, {'primaryApproverId': nid, 'effectiveFrom': '2026-11-02', 'note': 'x'})
check('ROU-01', 'Tuyến duyệt tự duyệt -> 422', s == 422 and code(b) == 'SELF_APPROVER', (s, b))
s, b = call('PUT', f'/approval-routes/{nid}', hr, {'primaryApproverId': 8, 'backupApproverId': 1, 'effectiveFrom': '2026-11-02', 'note': 'x'})
check('ROU-02', 'Người dự phòng thiếu văn bản chỉ định -> 422', s == 422 and code(b) == 'BACKUP_DESIGNATION_REQUIRED', (s, b))
s, b = call('PUT', f'/approval-routes/{nid}', hr, {'primaryApproverId': 8, 'backupApproverId': 1, 'backupDesignationRef': 'QD-UQ-01', 'effectiveFrom': '2026-11-02', 'note': 'x'})
check('ROU-03', 'Cập nhật tuyến duyệt hợp lệ', s == 200, (s, b))
s, b = call('PUT', f'/approval-routes/{nid}', emp, {'primaryApproverId': 9, 'effectiveFrom': '2026-11-02', 'note': 'x'})
check('ROU-04', 'Employee sửa tuyến duyệt -> 403', s == 403, s)

s, b = call('POST', f'/employees/{nid}/activate', hr)
check('EMP-35', 'Kích hoạt sau khi đủ hồ sơ -> ACTIVE', s == 200 and b['summary']['status'] == 'ACTIVE', (s, b))
s, b = call('GET', f'/contracts/{cid}', hr)
check('CON-18', 'HĐ DRAFT tự chuyển ACTIVE khi kích hoạt', b.get('status') == 'ACTIVE', b.get('status'))

# ---------------- Đề nghị cấp tài khoản -> Admin xử lý ----------------
s, b = call('POST', '/account-requests', hr, {'employeeId': nid, 'requestedRole': 'ADMIN', 'reason': 'x'})
check('ACC-01', 'HR đề nghị role ADMIN cho nhân viên -> 422', s == 422, (s, code(b)))
s, b = call('POST', '/account-requests', emp, {'employeeId': nid, 'requestedRole': 'EMPLOYEE', 'reason': 'x'})
check('ACC-02', 'Employee tạo đề nghị cấp TK -> 403', s == 403, s)
s, b = call('POST', '/account-requests', hr, {'employeeId': nid, 'requestedRole': 'EMPLOYEE', 'reason': 'Nhân viên mới'})
check('ACC-03', 'HR tạo đề nghị cấp TK', s == 201, (s, b))
rid = b['id']
s, b = call('POST', '/account-requests', hr, {'employeeId': nid, 'requestedRole': 'EMPLOYEE', 'reason': 'trùng'})
check('ACC-04', 'Đề nghị trùng -> 409', s == 409, (s, code(b)))
s, b = call('POST', f'/account-requests/{rid}/process', hr, {})
check('ACC-05', 'HR tự xử lý đề nghị -> 403', s == 403, s)
s, b = call('POST', f'/account-requests/{rid}/process', adm, {})
check('ACC-06', 'Admin xử lý đề nghị -> tạo TK + MK tạm', s == 200 and b.get('temporaryPassword'), (s, b))
newpw = b.get('temporaryPassword')
newacc = b['account']['id']
s, b = call('POST', f'/account-requests/{rid}/process', adm, {})
check('ACC-07', 'Xử lý lại đề nghị đã DONE -> 409', s == 409, s)
s, b = call('POST', '/auth/login', body={'email': f'tst{TS2}@hnqmedia.example', 'password': newpw})
check('ACC-08', 'NV mới đăng nhập bằng MK tạm', s == 200 and b['mustChangePassword'], (s, code(b)))
nt = b['token']
s, b = call('GET', '/leave-balances/me', nt)
check('ACC-08b', 'NV dùng MK tạm gọi API nghiệp vụ -> 403 PASSWORD_CHANGE_REQUIRED', s == 403 and code(b) == 'PASSWORD_CHANGE_REQUIRED', (s, code(b)))
s, b = call('POST', '/auth/change-password', nt, {'currentPassword': newpw, 'newPassword': 'NhanVien@2026'})
check('ACC-08c', 'NV đổi MK tạm thành công', s == 200, (s, code(b)))
newpw, nt = 'NhanVien@2026', b.get('token')
s, b = call('GET', '/leave-balances/me', nt)
check('LEA-B1', 'NV mới có quỹ phép năm (tự cấp theo tháng làm việc)', s == 200 and float(b['remainingDays']) > 0,
      f"remainingDays={b.get('remainingDays')} id={b.get('id')} -> NV mới không có quỹ phép, HR không thể điều chỉnh vì chưa có bản ghi leave_balance")
s, b = call('GET', f'/leave-balances?employeeId={nid}', hr)
check('LEA-B2', 'HR có id quỹ phép để điều chỉnh cho NV mới', s == 200 and b and b[0].get('id'), b[0].get('id') if b else b)

# Admin: tài khoản
s, b = call('POST', '/accounts', adm, {'email': 'x@y.com', 'role': 'SUPERUSER', 'reason': 'x'})
check('ACC-09', 'Role không hợp lệ -> 422', s == 422, s)
s, b = call('POST', '/accounts', adm, {'employeeId': 9, 'email': 'dup@x.com', 'role': 'EMPLOYEE', 'reason': 'x'})
check('ACC-10', 'NV đã có TK -> 409', s == 409, (s, code(b)))
s, b = call('POST', '/accounts', adm, {'email': 'k2@x.com', 'role': 'KIOSK', 'reason': 'x'})
check('ACC-11', 'KIOSK thiếu điểm chấm công -> 422', s == 422, (s, code(b)))
s, b = call('POST', '/accounts', adm, {'employeeId': 12, 'email': 'a@x.com', 'role': 'ADMIN', 'reason': 'x'})
check('ACC-12', 'Admin gắn hồ sơ NV -> 422', s == 422, (s, code(b)))
s, b = call('POST', '/accounts', adm, {'email': 'a2@x.com', 'role': 'ADMIN', 'reason': 'x', 'temporaryPassword': '123'})
check('ACC-13', 'MK tạm yếu -> 422', s == 422, (s, code(b)))
s, me = call('GET', '/auth/me', adm)
s, b = call('POST', f"/accounts/{me['accountId']}/lock", adm, {'reason': 'x'})
check('ACC-14', 'Admin tự khóa mình -> 422', s == 422, (s, code(b)))
s, b = call('PATCH', f"/accounts/{me['accountId']}/role", adm, {'role': 'HR', 'reason': 'x'})
check('ACC-15', 'Admin tự đổi role -> 403', s == 403, (s, code(b)))
s, b = call('POST', f'/accounts/{newacc}/lock', adm, {'reason': 'kt'})
s2, _ = call('GET', '/auth/me', nt)
check('ACC-16', 'Khóa TK -> token hiện tại bị thu hồi ngay', b.get('status') == 'LOCKED' and s2 == 401, (b.get('status'), s2))
s, b = call('POST', '/auth/login', body={'email': f'tst{TS2}@hnqmedia.example', 'password': newpw})
check('ACC-17', 'TK bị khóa không đăng nhập được', s == 401 and code(b) == 'ACCOUNT_UNAVAILABLE', (s, b))
call('POST', f'/accounts/{newacc}/unlock', adm, {'reason': 'kt'})
s, b = call('POST', '/auth/login', body={'email': f'tst{TS2}@hnqmedia.example', 'password': newpw})
check('ACC-18', 'Mở khóa -> đăng nhập lại được', s == 200, s)
s, b = call('POST', '/accounts/999999/lock', adm, {'reason': 'x'})
check('ACC-19', 'Khóa TK không tồn tại -> 404', s == 404, s)
s, b = call('GET', '/accounts', hr)
check('ACC-20', 'HR xem danh sách TK -> 403', s == 403, s)

# grants
s, b = call('POST', '/grants', adm, {'accountId': me['accountId'], 'permission': 'APPROVE', 'reason': 'x', 'decisionRef': 'x'})
check('GRA-01', 'Cấp grant lương cho Admin -> 422', s == 422 and code(b) == 'ADMIN_CANNOT_HOLD_GRANT', (s, b))
s, b = call('POST', '/grants', adm, {'accountId': newacc, 'permission': 'XYZ', 'reason': 'x', 'decisionRef': 'x'})
check('GRA-02', 'Quyền payroll không hợp lệ -> 422', s == 422, s)
s, b = call('POST', '/grants', adm, {'accountId': newacc, 'permission': 'VIEW', 'periodId': 999999, 'reason': 'x', 'decisionRef': 'x'})
check('GRA-03', 'Grant cho kỳ lương không tồn tại -> 404/422', s in (404, 422), (s, code(b)))
s, b = call('POST', '/grants', adm, {'accountId': newacc, 'permission': 'VIEW', 'reason': 'x', 'decisionRef': 'x'})
g1 = b.get('id')
s, b = call('POST', '/grants', adm, {'accountId': newacc, 'permission': 'VIEW', 'reason': 'x', 'decisionRef': 'x'})
check('GRA-04', 'Grant trùng (cùng quyền, đang hiệu lực) bị chặn', s == 409, f'status={s} -> cho phép tạo grant trùng')
s, b = call('POST', '/grants', adm, {'accountId': newacc, 'permission': 'APPROVE', 'reason': 'x', 'decisionRef': 'x'})
s2, b2 = call('POST', '/grants', adm, {'accountId': newacc, 'permission': 'PREPARE', 'reason': 'x', 'decisionRef': 'x'})
check('GRA-05', 'Một người giữ cả PREPARE và APPROVE bị cảnh báo/chặn (SoD)', s2 != 201, f'status={s2} -> cho phép 1 TK giữ PREPARE+APPROVE (chỉ chặn ở bước duyệt)')
for g in call('GET', '/grants', adm)[1]:
    if g['accountId'] == newacc and g['revokedAt'] is None:
        call('POST', f"/grants/{g['id']}/revoke", adm, {'reason': 'dọn test'})
s, b = call('POST', f'/grants/{g1}/revoke', adm, {'reason': 'x'})
check('GRA-06', 'Thu hồi grant đã thu hồi -> 409', s == 409, s)

# ---------------- Phòng ban ----------------
s, b = call('POST', '/departments', hr, {'code': 'MGMT', 'name': 'Trùng', 'decisionRef': 'QD'})
check('DEP-01', 'Trùng mã phòng ban -> 409', s == 409, (s, code(b)))
s, b = call('POST', '/departments', emp, {'code': 'X1', 'name': 'X', 'decisionRef': 'QD'})
check('DEP-02', 'Employee tạo phòng ban -> 403', s == 403, s)
s, b = call('POST', '/departments', hr, {'code': 'QA' + TS, 'name': 'Phòng kiểm thử', 'decisionRef': 'QD'})
check('DEP-03', 'HR tạo phòng ban', s == 201, (s, b))
did = b['id']
s, b = call('PATCH', '/departments/3', hr, {'code': 'CONTENT', 'name': 'Content', 'active': False, 'decisionRef': 'QD'})
check('DEP-04', 'Ngừng phòng ban còn nhân sự -> 409', s == 409, (s, code(b)))
call('PATCH', f'/departments/{did}', hr, {'code': 'QA' + TS, 'name': 'Phòng kiểm thử', 'active': False, 'decisionRef': 'QD'})
s, b = call('POST', '/employees', hr, emp_body(departmentId=did))
check('DEP-05', 'Tạo NV vào phòng ban đã ngừng hoạt động -> 422', s == 422, f'status={s} -> cho phép')

# ---------------- Sửa hồ sơ / nghỉ việc ----------------
s, b = call('PATCH', f'/employees/{nid}', hr, {'fullName': 'Đổi tên', 'reason': 'x', 'version': 0})
check('EMP-36', 'Sửa với version cũ -> 409 VERSION_CONFLICT', s == 409 and code(b) == 'VERSION_CONFLICT', (s, code(b)))
s, b = call('PATCH', '/me/profile', emp, {'phone': '0912345678'})
check('EMP-37', 'NV tự sửa SĐT', s == 200, s)
s, b = call('PATCH', '/me/profile', emp, {'phone': '<script>'})
check('EMP-38', 'NV tự sửa SĐT không hợp lệ -> 422', s == 422, f'status={s} -> chấp nhận SĐT "<script>"')
call('PATCH', '/me/profile', emp, {'phone': '0901000009'})
s, b = call('PATCH', '/me/profile', adm, {'phone': '0912345678'})
check('EMP-39', 'Admin (không hồ sơ) sửa /me/profile -> 403', s == 403, s)
s, b = call('POST', f'/employees/{nid}/terminate', hr, {'terminationDate': '2026-10-01', 'reason': 'x'})
check('EMP-40', 'Nghỉ việc trước ngày vào làm -> 422', s == 422, (s, code(b)))
s, b = call('POST', f'/employees/{nid}/terminate', hr, {'terminationDate': '2026-12-31', 'reason': 'Nghỉ việc'})
check('EMP-41', 'Cho nghỉ việc ngày tương lai', s == 200, (s, b))
s, b = call('GET', f'/employees/{nid}', hr)
check('EMP-42', 'Nghỉ việc tương lai: trạng thái vẫn ACTIVE tới ngày nghỉ', b['summary']['status'] != 'TERMINATED',
      f"status={b['summary']['status']} ngay lập tức dù ngày nghỉ 31/12 (lương/chấm công tháng 12 có thể bị loại)")
s, b = call('POST', '/auth/login', body={'email': f'tst{TS2}@hnqmedia.example', 'password': newpw})
check('EMP-43', 'Nghỉ việc tương lai: vẫn đăng nhập được (BUG-13)', s == 200, s)
s, b = call('GET', f'/contracts/{cid}', hr)
check('EMP-44', 'Nghỉ việc tương lai: HĐ vẫn hiệu lực đến ngày nghỉ', b['status'] == 'ACTIVE', f"HĐ chuyển {b['status']} ngay")

print('IDS', nid, cid, xss_id, newacc)
summary('hr')
