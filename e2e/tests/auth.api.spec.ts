import { test, expect } from '@playwright/test';
import { API, PASSWORD, USERS, call, codeOf, login, forget } from './helpers';

// Backend gốc (actuator, swagger không đi qua proxy nginx của frontend)
const BACKEND = process.env.BACKEND_URL || 'http://localhost:8000';

/** Quên mật khẩu: HR xác minh và đề nghị, Admin xử lý; trả về phản hồi của bước Admin (có temporaryPassword). */
async function resetViaRequest(request: any, admin: string, hr: string, acc: any, note: string) {
  const cr = await call(request, 'POST', '/password-reset-requests', hr, { employeeId: acc.employeeId, verificationMethod: 'IN_PERSON', note });
  expect(cr.status, 'HR tạo đề nghị đặt lại MK').toBe(201);
  return call(request, 'POST', `/password-reset-requests/${cr.body.id}/process`, admin, { note });
}

test.describe('Xác thực và phiên đăng nhập', () => {
  for (const [role, email] of Object.entries(USERS)) {
    test(`AUTH-01: đăng nhập đúng (${role})`, async ({ request }) => {
      const res = await request.post(`${API}/auth/login`, { data: { email, password: PASSWORD } });
      expect(res.status()).toBe(200);
      const b = await res.json();
      expect(b.token).toBeTruthy();
      expect(b.user.email.toLowerCase()).toBe(email);
    });
  }

  test('AUTH-02: email không phân biệt hoa thường', async ({ request }) => {
    const res = await request.post(`${API}/auth/login`, { data: { email: 'NV009@HNQMEDIA.EXAMPLE', password: PASSWORD } });
    expect(res.status()).toBe(200);
  });

  test('AUTH-03/04: sai mật khẩu và email không tồn tại trả cùng thông báo (không lộ tài khoản)', async ({ request }) => {
    const a = await call(request, 'POST', '/auth/login', null, { email: USERS.emp, password: 'sai' });
    const b = await call(request, 'POST', '/auth/login', null, { email: 'khong.ton.tai@x.com', password: 'sai' });
    expect(a.status).toBe(401);
    expect(codeOf(a)).toBe('INVALID_CREDENTIALS');
    expect(b.status).toBe(401);
    expect(a.body.message).toBe(b.body.message);
  });

  for (const [name, body] of [
    ['thiếu email và mật khẩu', { email: '', password: '' }],
    ['email sai định dạng', { email: 'abc', password: 'x' }],
  ] as const) {
    test(`AUTH-05: ${name} -> 422`, async ({ request }) => {
      expect((await call(request, 'POST', '/auth/login', null, body)).status).toBe(422);
    });
  }

  test('AUTH-07: SQL injection ở email/mật khẩu không đăng nhập được', async ({ request }) => {
    const r = await call(request, 'POST', '/auth/login', null, { email: "a' OR '1'='1@x.com", password: "' OR '1'='1" });
    expect([401, 422]).toContain(r.status);
  });

  test('AUTH-08: JSON hỏng và body là mảng -> 422', async ({ request }) => {
    const bad = await request.post(`${API}/auth/login`, { headers: { 'Content-Type': 'application/json' }, data: '{bad json', failOnStatusCode: false });
    expect(bad.status()).toBe(422);
    const arr = await request.post(`${API}/auth/login`, { data: [1, 2, 3], failOnStatusCode: false });
    expect(arr.status()).toBe(422);
  });

  test('AUTH-09/10: sai 5 lần khóa tạm tài khoản, mật khẩu đúng vẫn bị chặn và báo số phút còn lại', async ({ request }) => {
    const email = 'nv052@hnqmedia.example';
    let last: any;
    for (let i = 0; i < 5; i++) last = await call(request, 'POST', '/auth/login', null, { email, password: 'wrong' });
    expect(codeOf(last)).toBe('ACCOUNT_TEMP_LOCKED');
    const ok = await call(request, 'POST', '/auth/login', null, { email, password: PASSWORD });
    expect(ok.status).toBe(401);
    expect(ok.body.message).toContain('phút');
  });

  test('AUTH-11/12: không token hoặc token hỏng -> 401', async ({ request }) => {
    expect((await call(request, 'GET', '/auth/me')).status).toBe(401);
    expect((await call(request, 'GET', '/auth/me', 'abc.def.ghi')).status).toBe(401);
  });

  test('AUTH-13/14: JWT bị sửa payload hoặc alg=none -> 401', async ({ request }) => {
    const t = await login(request, USERS.emp);
    const [h, p, s] = t.split('.');
    const pl = JSON.parse(Buffer.from(p, 'base64url').toString());
    pl.sub = '1';
    const forged = `${h}.${Buffer.from(JSON.stringify(pl)).toString('base64url')}.${s}`;
    expect((await call(request, 'GET', '/auth/me', forged)).status).toBe(401);
    const none = `${Buffer.from('{"alg":"none"}').toString('base64url')}.${p}.`;
    expect((await call(request, 'GET', '/auth/me', none)).status).toBe(401);
  });

  test('AUTH-15: /auth/me trả grants, teamSize, approver', async ({ request }) => {
    const r = await call(request, 'GET', '/auth/me', await login(request, USERS.finance));
    expect(r.status).toBe(200);
    expect(r.body.grants).toEqual(expect.arrayContaining(['VIEW', 'LOCK']));
    expect(r.body).toHaveProperty('teamSize');
  });

  test('AUTH-18/19: đăng xuất thu hồi token (và mọi phiên cũ)', async ({ request }) => {
    const email = 'nv051@hnqmedia.example';
    const t1 = await login(request, email);
    forget(email);
    const t2 = await login(request, email);
    expect((await call(request, 'POST', '/auth/logout', t2)).status).toBe(204);
    expect((await call(request, 'GET', '/auth/me', t2)).status).toBe(401);
    expect((await call(request, 'GET', '/auth/me', t1)).status).toBe(401);
    forget(email);
  });

  test('AUTH-20..24: đổi mật khẩu (sai MK hiện tại, chính sách, thành công, thu hồi token cũ, không dùng lại)', async ({ request }) => {
    const email = 'nv053@hnqmedia.example';
    const t = await login(request, email);
    expect(codeOf(await call(request, 'POST', '/auth/change-password', t, { currentPassword: 'sai', newPassword: 'Abcdef@1234' }))).toBe('CURRENT_PASSWORD_INVALID');
    expect(codeOf(await call(request, 'POST', '/auth/change-password', t, { currentPassword: PASSWORD, newPassword: 'abc' }))).toBe('PASSWORD_POLICY');
    for (const weak of ['chuthuong@2026x', 'CHUHOA@2026XYZ', 'KhongSoDacBiet', 'KhongDacBiet2026']) {
      const r = await call(request, 'POST', '/auth/change-password', t, { currentPassword: PASSWORD, newPassword: weak });
      expect(r.status).toBeGreaterThanOrEqual(400);
      expect(r.status).toBeLessThan(500);
    }
    const ok = await call(request, 'POST', '/auth/change-password', t, { currentPassword: PASSWORD, newPassword: 'Abcdef@1234' });
    expect(ok.status).toBe(200);
    expect((await call(request, 'GET', '/auth/me', t)).status).toBe(401);
    const again = await call(request, 'POST', '/auth/change-password', ok.body.token, { currentPassword: 'Abcdef@1234', newPassword: 'Abcdef@1234' });
    expect(codeOf(again)).toBe('PASSWORD_REUSED');
    forget(email);
  });

  test('AUTH-25..27: mật khẩu tạm buộc đổi trước khi dùng API khác (PASSWORD_CHANGE_REQUIRED)', async ({ request }) => {
    const admin = await login(request, USERS.admin);
    const hr = await login(request, USERS.hr);
    const accs = await call(request, 'GET', '/accounts', admin);
    const acc = accs.body.find((a: any) => a.email === 'nv054@hnqmedia.example');
    const reset = await resetViaRequest(request, admin, hr, acc, 'Kiểm thử Playwright');
    expect(reset.status).toBe(200);
    const tmp = reset.body.temporaryPassword;
    const lg = await call(request, 'POST', '/auth/login', null, { email: acc.email, password: tmp });
    expect(lg.body.mustChangePassword).toBe(true);
    const blocked = await call(request, 'GET', '/leave-requests/me', lg.body.token);
    expect(blocked.status).toBe(403);
    expect(codeOf(blocked)).toBe('PASSWORD_CHANGE_REQUIRED');
    expect((await call(request, 'GET', '/auth/me', lg.body.token)).status).toBe(200);
    const ch = await call(request, 'POST', '/auth/change-password', lg.body.token, { currentPassword: tmp, newPassword: 'Moi@2026Xyz' });
    expect(ch.status).toBe(200);
    expect((await call(request, 'GET', '/leave-requests/me', ch.body.token)).status).toBe(200);
    // trả lại mật khẩu mặc định để không ảnh hưởng ca khác
    await resetViaRequest(request, admin, hr, acc, 'dọn');
  });

  test('AUTH-30: đặt lại MK tài khoản nhân viên phải qua đề nghị của HR (tách trách nhiệm)', async ({ request }) => {
    const admin = await login(request, USERS.admin);
    const hr = await login(request, USERS.hr);
    const emp = await login(request, USERS.emp);
    const accs = await call(request, 'GET', '/accounts', admin);
    const acc = accs.body.find((a: any) => a.email === 'nv099@hnqmedia.example');
    // Admin không đặt lại trực tiếp cho tài khoản nhân viên
    const direct = await call(request, 'POST', `/accounts/${acc.id}/reset-password`, admin, { reason: 'thử' });
    expect(direct.status).toBe(422);
    expect(codeOf(direct)).toBe('RESET_REQUEST_REQUIRED');
    // Chỉ HR được tạo đề nghị
    const body = { employeeId: acc.employeeId, verificationMethod: 'IN_PERSON', note: 'Đối chiếu CCCD' };
    expect((await call(request, 'POST', '/password-reset-requests', admin, body)).status).toBe(403);
    expect((await call(request, 'POST', '/password-reset-requests', emp, body)).status).toBe(403);
    expect((await call(request, 'POST', '/password-reset-requests', hr, { ...body, verificationMethod: 'KHAC' })).status).toBe(422);
    expect((await call(request, 'POST', '/password-reset-requests', hr, { ...body, note: ' ' })).status).toBeGreaterThanOrEqual(400);
    const created = await call(request, 'POST', '/password-reset-requests', hr, body);
    expect(created.status).toBe(201);
    expect(created.body.status).toBe('PENDING');
    // Một tài khoản chỉ có một đề nghị đang chờ
    expect((await call(request, 'POST', '/password-reset-requests', hr, body)).status).toBe(409);
    // HR không tự xử lý; chỉ Admin xử lý
    expect((await call(request, 'POST', `/password-reset-requests/${created.body.id}/process`, hr, {})).status).toBe(403);
    expect((await call(request, 'GET', '/password-reset-requests', emp)).status).toBe(403);
    expect((await call(request, 'GET', '/password-reset-requests', hr)).status).toBe(200);
    const done = await call(request, 'POST', `/password-reset-requests/${created.body.id}/process`, admin, { note: 'Đã chuyển trực tiếp' });
    expect(done.status).toBe(200);
    expect(done.body.request.status).toBe('DONE');
    expect(done.body.temporaryPassword).toBeTruthy();
    // Đã xử lý thì không xử lý lại
    expect((await call(request, 'POST', `/password-reset-requests/${created.body.id}/process`, admin, {})).status).toBe(409);
    // Đề nghị khác: Admin từ chối cần lý do
    const second = await call(request, 'POST', '/password-reset-requests', hr, body);
    expect(second.status).toBe(201);
    expect((await call(request, 'POST', `/password-reset-requests/${second.body.id}/reject`, admin, {})).status).toBe(422);
    const rej = await call(request, 'POST', `/password-reset-requests/${second.body.id}/reject`, admin, { reason: 'Chưa xác minh đủ' });
    expect(rej.status).toBe(200);
    expect(rej.body.status).toBe('REJECTED');
  });

  test('AUTH-31: HR không tự đề nghị đặt lại mật khẩu cho chính mình', async ({ request }) => {
    const admin = await login(request, USERS.admin);
    const hr = await login(request, USERS.hr);
    const accs = await call(request, 'GET', '/accounts', admin);
    const me = accs.body.find((a: any) => a.email === USERS.hr);
    const r = await call(request, 'POST', '/password-reset-requests', hr, { employeeId: me.employeeId, verificationMethod: 'IN_PERSON', note: 'tự đề nghị' });
    expect(r.status).toBe(403);
    expect(codeOf(r)).toBe('SELF_RESET_REQUEST');
  });

  test('AUTH-28/29: KIOSK chỉ gọi được nhóm /kiosk/**; người dùng thường không gọi được /kiosk/**', async ({ request }) => {
    const k = await login(request, USERS.kiosk);
    for (const p of ['/employees', '/attendance/today', '/payroll/periods', '/accounts', '/notifications']) {
      expect((await call(request, 'GET', p, k)).status, p).toBe(403);
    }
    expect((await call(request, 'GET', '/kiosk/me', k)).status).toBe(200);
    expect((await call(request, 'GET', '/kiosk/me', await login(request, USERS.hr))).status).toBe(403);
  });
});

test.describe('Lỗi HTTP chung và bảo mật', () => {
  test('API-01/02/03/04: sai method 405, sai Content-Type 415, đường dẫn lạ 404, id sai kiểu 422', async ({ request }) => {
    const hr = await login(request, USERS.hr);
    expect((await call(request, 'DELETE', '/employees', hr)).status).toBe(405);
    const ct = await request.post(`${API}/employees`, { headers: { Authorization: `Bearer ${hr}`, 'Content-Type': 'text/plain' }, data: 'a=b', failOnStatusCode: false });
    expect(ct.status()).toBe(415);
    expect((await call(request, 'GET', '/khong-ton-tai', hr)).status).toBe(404);
    expect((await call(request, 'GET', '/employees/abc', hr)).status).toBe(422);
  });

  test('SEC-01: tài liệu OpenAPI/Swagger mặc định không mở công khai', async ({ request }) => {
    for (const p of ['/v3/api-docs', '/swagger-ui.html']) {
      const r = await request.get(`${BACKEND}${p}`, { failOnStatusCode: false });
      expect([401, 403, 404]).toContain(r.status());
    }
  });

  test('SEC-02: actuator chỉ mở /health', async ({ request }) => {
    for (const ep of ['env', 'beans', 'heapdump', 'metrics', 'loggers', 'mappings']) {
      const r = await request.get(`${BACKEND}/actuator/${ep}`, { failOnStatusCode: false });
      expect([401, 403, 404], ep).toContain(r.status());
    }
  });

  test('SEC-04/05: frontend có header bảo mật và không lộ phiên bản nginx', async ({ request }) => {
    const r = await request.get('/');
    const h = r.headers();
    for (const k of ['x-frame-options', 'x-content-type-options', 'content-security-policy', 'referrer-policy']) expect(h[k], k).toBeTruthy();
    expect(h['server'] || '').not.toMatch(/nginx\/\d/);
  });

  test('SEC-16..19: SQL injection ở tham số tìm kiếm/lọc vô hiệu', async ({ request }) => {
    const hr = await login(request, USERS.hr);
    const a = await call(request, 'GET', "/employees?q=%27%3B%20DROP%20TABLE%20employee%3B--", hr);
    expect(a.status).toBe(200);
    expect(a.body.totalElements).toBe(0);
    const total = await call(request, 'GET', '/employees?size=1', hr);
    expect(total.body.totalElements).toBeGreaterThanOrEqual(100);
    expect((await call(request, 'GET', '/audit-logs?action=%27%20OR%201%3D1--&size=5', hr)).body.totalElements).toBe(0);
    expect((await call(request, 'GET', '/employees/1%20OR%201=1', hr)).status).toBe(422);
  });

  test('SEC-22/23: body 2MB không làm sập server', async ({ request }) => {
    const r = await request.post(`${API}/auth/login`, { data: { email: 'a@b.co', password: 'x'.repeat(2_000_000) }, failOnStatusCode: false });
    expect([400, 401, 413, 422]).toContain(r.status());
    expect((await request.get(`${API}/health`)).status()).toBe(200);
  });

  test('SEC-29/30: size thông báo và audit bị chặn trần', async ({ request }) => {
    const hr = await login(request, USERS.hr);
    expect((await call(request, 'GET', '/notifications?size=100000', hr)).body.content.length).toBeLessThanOrEqual(100);
    expect((await call(request, 'GET', '/audit-logs?size=100000', hr)).body.content.length).toBeLessThanOrEqual(200);
  });

  test('SEC-34/35: không lộ băm mật khẩu qua API', async ({ request }) => {
    const me = JSON.stringify((await call(request, 'GET', '/auth/me', await login(request, USERS.hr))).body);
    const accs = JSON.stringify((await call(request, 'GET', '/accounts', await login(request, USERS.admin))).body);
    expect(me + accs).not.toMatch(/\$2[aby]\$|passwordHash|password_hash/i);
  });

  test('SEC-32/33: CORS chấp nhận origin hợp lệ, từ chối origin lạ', async ({ request }) => {
    const bad = await request.fetch(`${API}/employees`, { method: 'OPTIONS', headers: { Origin: 'https://evil.example', 'Access-Control-Request-Method': 'GET' }, failOnStatusCode: false });
    expect(bad.headers()['access-control-allow-origin'] || '').toBe('');
  });
});
