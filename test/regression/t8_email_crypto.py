"""Email service (outbox + Mailpit) và mã hóa dữ liệu nhạy cảm (CCCD, số tài khoản) khi lưu.

Cần psql (HRFLOW_PSQL) để kiểm tra dữ liệu lưu trong CSDL. Nếu Mailpit chạy (HRFLOW_MAILPIT, mặc định http://localhost:8025)
thì kiểm tra thêm hộp thư thật; không chạy thì bỏ qua phần đó.
"""
import os
import shlex
import subprocess
import time
import urllib.request

from h import *

PSQL = os.environ.get('HRFLOW_PSQL', 'docker exec -i hr-payroll-db-1 psql -U hr_payroll -d hr_payroll -tA -v ON_ERROR_STOP=1')
MAILPIT = os.environ.get('HRFLOW_MAILPIT', 'http://localhost:8025').rstrip('/')
TS = str(int(time.time()))[-6:]


def sql(q):
    r = subprocess.run(shlex.split(PSQL), input=q, capture_output=True, text=True, encoding='utf-8')
    if r.returncode != 0:
        raise RuntimeError(r.stderr)
    return r.stdout.strip()


def mailpit_messages():
    try:
        with urllib.request.urlopen(MAILPIT + '/api/v1/messages?limit=500', timeout=5) as r:
            return json.loads(r.read())
    except Exception:
        return None


def wait_email(recipient, subject_part, timeout=45):
    end = time.time() + timeout
    while time.time() < end:
        s, b = call('GET', '/email-logs?size=100', login(HR))
        for e in b['content']:
            if e['recipient'] == recipient and subject_part in e['subject'] and e['status'] == 'SENT':
                return e
        time.sleep(3)
    return None


hr, adm, emp, lead, dir_ = login(HR), login(ADMIN), login(EMP), login(LEAD), login(DIR)

# ============================ EMAIL ============================
s, b = call('GET', '/email-logs', hr); check('EM-01', 'HR xem nhật ký email', s == 200 and 'content' in b, s)
s, b = call('GET', '/email-logs', adm); check('EM-02', 'Admin xem nhật ký email (chỉ metadata)', s == 200, s)
s, b = call('GET', '/email-logs', emp); check('EM-03', 'Employee xem nhật ký email -> 403', s == 403, s)
s, b = call('GET', '/email-logs', lead); check('EM-04', 'Manager xem nhật ký email -> 403', s == 403, s)
s, b = call('GET', '/email-logs?status=KHAC', hr); check('EM-05', 'Lọc trạng thái email sai -> 422', s == 422, s)
s, b = call('GET', '/email-logs?status=SENT&size=5', hr); check('EM-06', 'Lọc email đã gửi (SENT)', s == 200 and all(x['status'] == 'SENT' for x in b['content']), s)
s, b = call('GET', '/email-logs?size=100000', hr); check('EM-07', 'size email bị chặn trần 100', s == 200 and len(b['content']) <= 100, s)
s, b = call('GET', '/email-logs'); check('EM-08', 'Không đăng nhập xem nhật ký email -> 401', s == 401, s)
s, b = call('GET', '/email-logs?size=5', hr)
check('EM-09', 'Nhật ký email không trả nội dung thư (body)', s == 200 and all('body' not in x for x in b['content']), '')
s, b = call('GET', '/notifications/preferences', login('nv020@hnqmedia.example')); check('EM-10', 'Mặc định bật nhận email khi chưa chọn', b['emailEnabled'] is True, b)

# sự kiện -> email: gửi đơn nghỉ (Lead nhận), duyệt (nhân viên nhận)
t = login('nv044@hnqmedia.example')
s, l = call('POST', '/leave-requests?submit=true', t, dict(leaveTypeId=3, unit='FULL_DAY', startDate='2026-12-14', endDate='2026-12-14', reason='email'))
e1 = wait_email('nv008@hnqmedia.example', 'Đơn nghỉ chờ duyệt')
check('EM-11', 'Gửi đơn nghỉ -> người duyệt (Lead) nhận email "Đơn nghỉ chờ duyệt"', e1 is not None, e1)
s, b = call('POST', f"/leave-requests/{l['id']}/approve", lead, {'reason': 'ok'})
e2 = wait_email('nv044@hnqmedia.example', 'Đơn nghỉ được duyệt')
check('EM-12', 'Duyệt đơn -> nhân viên nhận email "Đơn nghỉ được duyệt"', e2 is not None, e2)
check('EM-13', 'Email gửi thành công ngay lần đầu (attempts = 1, không lỗi)', e2 is not None and e2['attempts'] == 1 and not e2['lastError'], e2)
s, l2 = call('POST', '/leave-requests?submit=true', t, dict(leaveTypeId=3, unit='FULL_DAY', startDate='2026-12-15', endDate='2026-12-15', reason='từ chối'))
call('POST', f"/leave-requests/{l2['id']}/reject", lead, {'reason': 'Trùng lịch dự án'})
e3 = wait_email('nv044@hnqmedia.example', 'Đơn nghỉ bị từ chối')
check('EM-14', 'Từ chối đơn -> nhân viên nhận email "Đơn nghỉ bị từ chối"', e3 is not None, e3)

# tắt nhận email
t45 = login('nv045@hnqmedia.example')
call('PUT', '/notifications/preferences', t45, {'emailEnabled': False})
s, b = call('GET', '/notifications/preferences', t45); check('EM-15', 'Người dùng tắt nhận email được lưu', b['emailEnabled'] is False, b)
before = int(sql("SELECT count(*) FROM email_log WHERE recipient = 'nv045@hnqmedia.example'"))
s, l3 = call('POST', '/leave-requests?submit=true', t45, dict(leaveTypeId=3, unit='FULL_DAY', startDate='2026-12-16', endDate='2026-12-16', reason='opt-out'))
call('POST', f"/leave-requests/{l3['id']}/approve", lead, {'reason': 'ok'})
time.sleep(15)
after = int(sql("SELECT count(*) FROM email_log WHERE recipient = 'nv045@hnqmedia.example'"))
s, n = call('GET', '/notifications?size=5', t45)
check('EM-16', 'Đã tắt nhận email: vẫn có thông báo trong ứng dụng nhưng không có email mới', after == before and any('duyệt' in x['title'].lower() for x in n['content']), (before, after))
call('PUT', '/notifications/preferences', t45, {'emailEnabled': True})
s, l4 = call('POST', '/leave-requests?submit=true', t45, dict(leaveTypeId=3, unit='FULL_DAY', startDate='2026-12-17', endDate='2026-12-17', reason='bật lại'))
call('POST', f"/leave-requests/{l4['id']}/approve", lead, {'reason': 'ok'})
check('EM-17', 'Bật lại nhận email: email được gửi tiếp', wait_email('nv045@hnqmedia.example', 'Đơn nghỉ được duyệt') is not None, '')

# nội dung thư trong CSDL
body = sql("SELECT body FROM email_log WHERE recipient = 'nv044@hnqmedia.example' AND subject LIKE '%được duyệt%' ORDER BY id DESC LIMIT 1")
check('EM-18', 'Thư có lời chào, nội dung và nút mở HRFlow', 'Xin chào' in body and 'Mở HRFlow' in body and 'href="http://localhost:3000/leave-requests/me"' in body, body[:120])
check('EM-19', 'Thư không chứa mật khẩu/token', 'password' not in body.lower() and 'eyJ' not in body, '')
n_hr = int(sql("SELECT count(*) FROM user_account WHERE role = 'HR' AND status = 'ACTIVE'"))
n_digest = int(sql("SELECT count(*) FROM email_log WHERE subject LIKE '%Hợp đồng sắp hết hạn%' AND created_at::date = current_date"))
check('EM-20', f'Cảnh báo hợp đồng sắp hết hạn: một bản tổng hợp mỗi ngày cho mỗi HR (<= {n_hr} thư/ngày)', n_digest <= n_hr, n_digest)
check('EM-21', 'Không có email FAILED còn tồn đọng', int(sql("SELECT count(*) FROM email_log WHERE status = 'FAILED'")) == 0, '')
check('EM-22', 'Không có email gửi cho tài khoản KIOSK', int(sql("SELECT count(*) FROM email_log e JOIN user_account a ON a.id = e.account_id WHERE a.role = 'KIOSK'")) == 0, '')
msgs = mailpit_messages()
if msgs is not None:
    subjects = [m['Subject'] for m in msgs['messages']]
    check('EM-23', 'Mailpit (hộp thư giả) nhận được email "Đơn nghỉ được duyệt"', any('Đơn nghỉ được duyệt' in x for x in subjects), subjects[:3])
    to = [m['To'][0]['Address'] for m in msgs['messages']]
    check('EM-24', 'Mailpit nhận thư gửi đúng người nhận (nv044)', 'nv044@hnqmedia.example' in to, to[:3])
else:
    check('EM-23', 'Mailpit không chạy: bỏ qua kiểm tra hộp thư giả', True, 'không truy cập được ' + MAILPIT)

# ============================ MÃ HÓA DỮ LIỆU ============================
u = 'ENC' + TS
nid, bank = '079' + TS.zfill(9), '9' + TS.zfill(11)
s, b = call('POST', '/employees', hr, dict(code=u, fullName='Mã Hóa Thử', employeeType='FULL_TIME', hireDate='2026-11-02', wageRegion='REGION_I', departmentId=3, jobTitleId=7,
                                         workEmail=f'{u.lower()}@hnqmedia.example', nationalId=nid, bankName='VCB', bankAccountNo=bank))
eid = b['summary']['id'] if s == 201 else None
check('ENC-01', 'Tạo nhân viên có CCCD và số tài khoản', s == 201 and b['nationalId'] == nid and b['bankAccountNo'] == bank, (s, b.get('nationalId')))
raw = sql(f"SELECT national_id || '|' || bank_account_no FROM employee WHERE id = {eid}").split('|')
check('ENC-02', 'CSDL lưu CCCD dạng mã hóa (enc:v1:…), không chứa số thật', raw[0].startswith('enc:v1:') and nid not in raw[0], raw[0][:30])
check('ENC-03', 'CSDL lưu số tài khoản dạng mã hóa, không chứa số thật', raw[1].startswith('enc:v1:') and bank not in raw[1], raw[1][:30])
s, d = call('GET', f'/employees/{eid}', hr); check('ENC-04', 'HR xem hồ sơ: API trả CCCD/STK đã giải mã', d['nationalId'] == nid and d['bankAccountNo'] == bank, '')
s, d = call('GET', '/employees/9', emp); check('ENC-05', 'NV xem hồ sơ của chính mình: CCCD đã giải mã (12 số)', len(d['nationalId']) == 12 and d['nationalId'].isdigit(), d.get('nationalId'))
s, d = call('GET', f'/employees/{eid}', lead); check('ENC-06', 'Manager (không thuộc team) không xem được hồ sơ (404)', s == 404, s)
s, d = call('GET', '/employees/10', lead); check('ENC-07', 'Manager xem nhân viên team: ẩn CCCD/STK (BASIC)', d['nationalId'] is None and d['bankAccountNo'] is None, '')
s, d = call('GET', f'/employees/{eid}', adm); check('ENC-08', 'Admin xem hồ sơ: không có CCCD/STK (MINIMAL)', 'nationalId' not in d or d.get('nationalId') is None, '')
s, b = call('POST', '/employees', hr, dict(code=u + 'B', fullName='Trùng CCCD', employeeType='FULL_TIME', hireDate='2026-11-02', wageRegion='REGION_I', departmentId=3, jobTitleId=7,
                                         workEmail=f'{u.lower()}b@hnqmedia.example', nationalId=nid))
check('ENC-09', 'Trùng CCCD (đã mã hóa) vẫn bị chặn 409 nhờ mã hóa xác định', s == 409, (s, code(b)))
s, d0 = call('GET', f'/employees/{eid}', hr)
nid2 = '079' + str(int(TS) + 1).zfill(9)
s, b = call('PATCH', f'/employees/{eid}', hr, {'nationalId': nid2, 'reason': 'Đổi CCCD', 'version': d0['version']})
check('ENC-10', 'Sửa CCCD: API trả giá trị mới', s == 200 and b['nationalId'] == nid2, (s, code(b)))
raw2 = sql(f"SELECT national_id FROM employee WHERE id = {eid}")
check('ENC-11', 'Sau khi sửa CCCD vẫn lưu mã hóa và khác bản mã cũ', raw2.startswith('enc:v1:') and raw2 != raw[0], raw2[:20])
s, b = call('PATCH', f'/employees/{eid}', hr, {'fullName': 'Chỉ đổi tên', 'reason': 'x', 'version': b['version']})
check('ENC-12', 'Sửa trường khác không làm hỏng CCCD (giữ nguyên, vẫn giải mã được)', s == 200 and b['nationalId'] == nid2 and b['bankAccountNo'] == bank, '')
s, aud = call('GET', '/audit-logs?action=UPDATE_EMPLOYEE&size=5', hr)
dump = json.dumps(aud)
check('ENC-13', 'Nhật ký audit không chứa CCCD/STK (cả bản thật lẫn bản mã)', nid2 not in dump and nid not in dump and bank not in dump and 'enc:v1:' not in dump, '')
s, c = call('POST', '/contracts', hr, dict(employeeId=eid, contractNo='HD-' + u, contractType='INDEFINITE', startDate='2026-11-02', signedDate='2026-11-01', baseSalary=12000000, decisionRef='QD'))
s, doc = call('GET', f"/contracts/{c['id']}/document", hr)
check('ENC-14', 'Văn bản hợp đồng in ra có CCCD đã giải mã', s == 200 and doc['employee']['nationalId'] == nid2, doc.get('employee', {}).get('nationalId'))
s, b = call('PATCH', f'/employees/{eid}', hr, {'nationalId': 'abc', 'reason': 'x'}); check('ENC-15', 'CCCD sai định dạng vẫn bị chặn trước khi mã hóa (422)', s == 422, s)
check('ENC-16', 'Mọi CCCD/STK trong CSDL đều đã mã hóa (không còn bản rõ)', int(sql("SELECT count(*) FROM employee WHERE (national_id IS NOT NULL AND national_id NOT LIKE 'enc:v1:%') OR (bank_account_no IS NOT NULL AND bank_account_no NOT LIKE 'enc:v1:%')")) == 0, '')
check('ENC-17', 'Không có CCCD dạng số rõ nào còn xuất hiện trong bảng employee', int(sql("SELECT count(*) FROM employee WHERE national_id ~ '^[0-9]{9,12}$'")) == 0, '')
s, lst = call('GET', '/employees?size=5', hr)
check('ENC-18', 'Danh sách nhân viên không lộ CCCD/STK', all('nationalId' not in x and 'bankAccountNo' not in x for x in lst['content']), '')
s, b = call('POST', '/employees', hr, dict(code=u + 'C', fullName='Không CCCD', employeeType='FULL_TIME', hireDate='2026-11-02', wageRegion='REGION_I', departmentId=3, jobTitleId=7, workEmail=f'{u.lower()}c@hnqmedia.example'))
check('ENC-19', 'Nhân viên không có CCCD/STK: lưu NULL (không mã hóa chuỗi rỗng)', s == 201 and sql(f"SELECT coalesce(national_id,'NULL') FROM employee WHERE id = {b['summary']['id']}") == 'NULL', s)

summary('email_crypto')
