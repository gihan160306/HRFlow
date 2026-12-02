from h import *
import base64

# ---- Đăng nhập ----
for who in [ADMIN, HR, DIR, FIN, LEAD, EMP, KIOSK]:
    s, b = call('POST', '/auth/login', body={'email': who, 'password': PW})
    check('AUTH-01', f'Đăng nhập đúng {who}', s == 200 and b.get('token'), (s, b))
s, b = call('POST', '/auth/login', body={'email': 'NV009@HNQMEDIA.EXAMPLE', 'password': PW})
check('AUTH-02', 'Email không phân biệt hoa thường', s == 200, (s, code(b)))
s, b1 = call('POST', '/auth/login', body={'email': EMP, 'password': 'sai'})
s2, b2 = call('POST', '/auth/login', body={'email': 'khongtontai@x.com', 'password': 'sai'})
check('AUTH-03', 'Sai mật khẩu -> 401 INVALID_CREDENTIALS', s == 401 and code(b1) == 'INVALID_CREDENTIALS', (s, b1))
check('AUTH-04', 'Email không tồn tại -> cùng thông báo (không lộ tài khoản)', s2 == 401 and b1.get('message') == b2.get('message'), (s2, b2))
s, b = call('POST', '/auth/login', body={'email': '', 'password': ''})
check('AUTH-05', 'Thiếu email/mật khẩu -> 422', s == 422, (s, b))
s, b = call('POST', '/auth/login', body={'email': 'abc', 'password': 'x'})
check('AUTH-06', 'Email sai định dạng -> 422', s == 422, (s, b))
s, b = call('POST', '/auth/login', body={'email': "a' OR '1'='1@x.com", 'password': "' OR '1'='1"})
check('AUTH-07', 'SQL injection ở email -> không đăng nhập được', s in (401, 422), (s, b))
s, b = call('POST', '/auth/login', raw_body=b'{bad json')
check('AUTH-08', 'JSON hỏng -> 422', s == 422, (s, b))
# Đăng nhập sai 5 lần -> khóa tạm (dùng nv050)
for i in range(5):
    s, b = call('POST', '/auth/login', body={'email': 'nv050@hnqmedia.example', 'password': 'wrong'})
check('AUTH-09', 'Sai 5 lần -> ACCOUNT_TEMP_LOCKED', code(b) == 'ACCOUNT_TEMP_LOCKED', (s, b))
s, b = call('POST', '/auth/login', body={'email': 'nv050@hnqmedia.example', 'password': PW})
check('AUTH-10', 'Đang khóa tạm: mật khẩu đúng vẫn bị chặn, có số phút còn lại', s == 401 and 'phút' in b.get('message', ''), (s, b))

# ---- Token ----
s, b = call('GET', '/auth/me')
check('AUTH-11', 'Không token -> 401', s == 401, (s, b))
s, b = call('GET', '/auth/me', token='abc.def.ghi')
check('AUTH-12', 'Token hỏng -> 401', s == 401, (s, b))
t = login(EMP)
hdr, pl, sig = t.split('.')
pld = json.loads(base64.urlsafe_b64decode(pl + '=='))
pld['sub'] = '1'
forged = hdr + '.' + base64.urlsafe_b64encode(json.dumps(pld).encode()).decode().rstrip('=') + '.' + sig
s, b = call('GET', '/auth/me', token=forged)
check('AUTH-13', 'Sửa payload JWT (đổi sub) -> 401', s == 401, (s, b))
none_hdr = base64.urlsafe_b64encode(b'{"alg":"none"}').decode().rstrip('=')
s, b = call('GET', '/auth/me', token=none_hdr + '.' + pl + '.')
check('AUTH-14', 'JWT alg=none -> 401', s == 401, (s, b))
s, b = call('GET', '/auth/me', token=t)
check('AUTH-15', '/auth/me trả grants, teamSize, approver', s == 200 and 'grants' in b and 'teamSize' in b, b)
s, b = call('POST', '/auth/refresh', token=t)
check('AUTH-16', 'Refresh token -> token mới', s == 200 and b.get('token'), (s, b))
newt = b['token']
s, b = call('GET', '/auth/me', token=t)
check('AUTH-17', 'Token cũ vẫn dùng được sau refresh (không xoay vòng)', s == 200, s)
# logout
s, _ = call('POST', '/auth/logout', token=newt)
s1, _ = call('GET', '/auth/me', token=newt)
s2, _ = call('GET', '/auth/me', token=t)
check('AUTH-18', 'Logout thu hồi token', s == 204 and s1 == 401, (s, s1))
check('AUTH-19', 'Logout 1 thiết bị thu hồi luôn mọi phiên khác (token_version)', s2 == 401, s2)
TOK.pop(EMP, None)

# ---- Đổi mật khẩu (dùng nv051) ----
u = 'nv051@hnqmedia.example'
t = login(u)
s, b = call('POST', '/auth/change-password', t, {'currentPassword': 'sai', 'newPassword': 'Abcdef@1234'})
check('AUTH-20', 'Đổi MK: sai MK hiện tại -> 422', s == 422 and code(b) == 'CURRENT_PASSWORD_INVALID', (s, b))
s, b = call('POST', '/auth/change-password', t, {'currentPassword': PW, 'newPassword': 'abc'})
check('AUTH-21', 'Đổi MK: không đạt chính sách -> 422 PASSWORD_POLICY', code(b) == 'PASSWORD_POLICY', (s, b))
s, b = call('POST', '/auth/change-password', t, {'currentPassword': PW, 'newPassword': 'Abcdef@1234'})
check('AUTH-22', 'Đổi MK thành công trả token mới', s == 200 and b.get('token'), (s, b))
s2, _ = call('GET', '/auth/me', token=t)
check('AUTH-23', 'Token cũ bị thu hồi sau đổi MK', s2 == 401, s2)
t2 = b['token']
s, b = call('POST', '/auth/change-password', t2, {'currentPassword': 'Abcdef@1234', 'newPassword': 'Abcdef@1234'})
check('AUTH-24', 'Đổi MK trùng MK cũ -> PASSWORD_REUSED', code(b) == 'PASSWORD_REUSED', (s, b))

# ---- mustChangePassword có được backend ép không? ----
adm = login(ADMIN)
s, accs = call('GET', '/accounts', adm)
acc52 = next(a for a in accs if a['email'] == 'nv052@hnqmedia.example')
s, b = call('POST', f"/accounts/{acc52['id']}/reset-password", adm, {'reason': 'Kiểm thử'})
check('AUTH-25a', 'Admin đặt lại trực tiếp MK tài khoản nhân viên -> 422 RESET_REQUEST_REQUIRED', s == 422 and code(b) == 'RESET_REQUEST_REQUIRED', (s, b))
s, b = call('POST', '/password-reset-requests', login(HR), {'employeeId': acc52['employeeId'], 'verificationMethod': 'IN_PERSON', 'note': 'Kiểm thử: đối chiếu CCCD tại phòng HR'})
rid = b.get('id')
check('AUTH-25b', 'HR xác minh danh tính và đề nghị đặt lại MK -> 201 PENDING', s == 201 and b.get('status') == 'PENDING', (s, b))
s, b = call('POST', f"/password-reset-requests/{rid}/process", adm, {'note': 'Kiểm thử'})
tmp = b.get('temporaryPassword')
check('AUTH-25', 'Admin reset MK trả MK tạm đạt chính sách', s == 200 and tmp and len(tmp) >= 10, (s, b))
s, b = call('POST', '/auth/login', body={'email': 'nv052@hnqmedia.example', 'password': tmp})
check('AUTH-26', 'Đăng nhập MK tạm -> mustChangePassword=true', s == 200 and b.get('mustChangePassword') is True, (s, b))
tt = b['token']
s, b = call('GET', '/leave-requests/me', tt)
check('AUTH-27', 'Backend chặn gọi API nghiệp vụ khi chưa đổi MK tạm', s in (401, 403), f'status={s} (backend KHÔNG ép đổi mật khẩu)')

# ---- KIOSK tách biệt ----
k = login(KIOSK)
for p in ['/employees', '/attendance/today', '/payroll/periods', '/accounts', '/notifications']:
    s, _ = call('GET', p, k)
    check('AUTH-28', f'KIOSK gọi {p} -> 403', s == 403, s)
s, _ = call('GET', '/kiosk/me', login(HR))
check('AUTH-29', 'HR gọi /kiosk/me -> 403', s == 403, s)

# ---- HTTP lỗi chung ----
s, b = call('DELETE', '/employees', login(HR))
check('API-01', 'Sai method (DELETE /employees) -> 405', s == 405, (s, b))
s, b = call('POST', '/employees', login(HR), raw_body=b'a=b', headers={'Content-Type': 'text/plain'})
check('API-02', 'Sai Content-Type -> 415', s == 415, (s, b))
s, b = call('GET', '/khong-ton-tai', login(HR))
check('API-03', 'Đường dẫn không tồn tại -> 404', s == 404, (s, b))
s, b = call('GET', '/employees/abc', login(HR))
check('API-04', 'Path id sai kiểu -> 422', s == 422, (s, b))
s, b = call('GET', '/employees?page=-1&size=100000', login(HR))
check('API-05', 'page âm/size cực lớn được kiểm soát', s in (200, 422) and (s != 200 or len(b.get('content', b.get('items', []))) <= 200), (s, str(b)[:200]))
s, b = call('GET', '/health')
check('API-06', 'GET /health public', s == 200, s)
s, b = call('GET', ROOT + '/v3/api-docs')
check('SEC-01', 'Swagger/OpenAPI không mở công khai', s in (401, 403, 404), f'status={s} (tài liệu API lộ công khai)')
s, b = call('GET', ROOT + '/actuator/env')
check('SEC-02', '/actuator/env không lộ', s in (401, 403, 404), s)
# CORS
s, b = call('OPTIONS', '/employees', headers={'Origin': 'http://evil.com', 'Access-Control-Request-Method': 'GET'})
check('SEC-03', 'CORS chặn origin lạ', 'Access-Control-Allow-Origin' not in call.last_headers, call.last_headers.get('Access-Control-Allow-Origin'))
s, b = call('GET', WEB + '/')
hh = {k.lower(): v for k, v in call.last_headers.items()}
check('SEC-04', 'Frontend có header X-Frame-Options/CSP', 'x-frame-options' in hh or 'content-security-policy' in hh, list(hh.keys()))
check('SEC-05', 'Frontend không lộ phiên bản nginx', 'nginx/' not in hh.get('server', ''), hh.get('server'))
s, b = call('GET', WEB + '/employees/123')
check('FE-00', 'SPA deep-link (F5 tại /employees/123) trả index.html', s == 200 and b'<div id="root"' in (b if isinstance(b, bytes) else b''), s)
summary('auth')
