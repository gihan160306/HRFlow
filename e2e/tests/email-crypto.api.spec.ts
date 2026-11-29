import { test, expect, APIRequestContext } from '@playwright/test';
import { USERS, call, login, uniq } from './helpers';

const MAILPIT = process.env.MAILPIT_URL || 'http://localhost:8025';

async function waitEmail(request: APIRequestContext, recipient: string, subjectPart: string, timeoutMs = 45_000) {
  const hr = await login(request, USERS.hr);
  const end = Date.now() + timeoutMs;
  while (Date.now() < end) {
    const r = await call(request, 'GET', '/email-logs?size=100', hr);
    const e = r.body.content.find((x: any) => x.recipient === recipient && x.subject.includes(subjectPart) && x.status === 'SENT');
    if (e) return e;
    await new Promise((res) => setTimeout(res, 3000));
  }
  return null;
}

test.describe('Email service (outbox + Mailpit)', () => {
  // CSDL demo mới dựng xếp sẵn ~290 email "Phiếu lương mới" vào hàng đợi (job gửi 50 thư / 10 giây, bắt đầu sau 20 giây).
  // Chờ hàng đợi gửi hết trước, nếu không email của ca kiểm thử bị xếp sau và quá thời gian chờ (lỗi CI run #66).
  test.beforeAll(async ({ request }) => {
    test.setTimeout(240_000);
    const hr = await login(request, USERS.hr);
    const end = Date.now() + 210_000;
    while (Date.now() < end) {
      const r = await call(request, 'GET', '/email-logs?status=PENDING&size=1', hr);
      if (r.status === 200 && r.body.totalElements === 0) return;
      await new Promise((res) => setTimeout(res, 5000));
    }
    throw new Error('Hàng đợi email chưa gửi hết sau 210 giây');
  });

  test('EM-01..09: nhật ký email — quyền, lọc, trần size, không trả nội dung thư', async ({ request }) => {
    expect((await call(request, 'GET', '/email-logs', await login(request, USERS.hr))).status).toBe(200);
    expect((await call(request, 'GET', '/email-logs', await login(request, USERS.admin))).status).toBe(200);
    expect((await call(request, 'GET', '/email-logs', await login(request, USERS.emp))).status).toBe(403);
    expect((await call(request, 'GET', '/email-logs', await login(request, USERS.lead))).status).toBe(403);
    expect((await call(request, 'GET', '/email-logs?status=KHAC', await login(request, USERS.hr))).status).toBe(422);
    expect((await call(request, 'GET', '/email-logs')).status).toBe(401);
    const big = await call(request, 'GET', '/email-logs?size=100000', await login(request, USERS.hr));
    expect(big.body.content.length).toBeLessThanOrEqual(100);
    expect(big.body.content.every((x: any) => !('body' in x))).toBe(true);
  });

  test('EM-11..14: gửi đơn nghỉ -> Lead nhận email; duyệt/từ chối -> nhân viên nhận email', async ({ request }) => {
    test.setTimeout(150_000); // ba lần chờ email, mỗi lần tối đa 45 giây
    const t = await login(request, 'nv044@hnqmedia.example');
    const lead = await login(request, USERS.lead);
    const l = await call(request, 'POST', '/leave-requests?submit=true', t, { leaveTypeId: 3, unit: 'FULL_DAY', startDate: '2027-01-11', endDate: '2027-01-11', reason: 'email' });
    expect(await waitEmail(request, 'nv008@hnqmedia.example', 'Đơn nghỉ chờ duyệt')).not.toBeNull();
    await call(request, 'POST', `/leave-requests/${l.body.id}/approve`, lead, { reason: 'ok' });
    const sent = await waitEmail(request, 'nv044@hnqmedia.example', 'Đơn nghỉ được duyệt');
    expect(sent).not.toBeNull();
    expect(sent.attempts).toBe(1);
    expect(sent.lastError).toBeFalsy();
    const l2 = await call(request, 'POST', '/leave-requests?submit=true', t, { leaveTypeId: 3, unit: 'FULL_DAY', startDate: '2027-01-12', endDate: '2027-01-12', reason: 'từ chối' });
    await call(request, 'POST', `/leave-requests/${l2.body.id}/reject`, lead, { reason: 'Trùng lịch dự án' });
    expect(await waitEmail(request, 'nv044@hnqmedia.example', 'Đơn nghỉ bị từ chối')).not.toBeNull();
  });

  test('EM-15..17: tắt nhận email thì vẫn có thông báo trong ứng dụng nhưng không có email; bật lại thì gửi tiếp', async ({ request }) => {
    const email = 'nv045@hnqmedia.example';
    const t = await login(request, email);
    const lead = await login(request, USERS.lead);
    const hr = await login(request, USERS.hr);
    expect((await call(request, 'GET', '/notifications/preferences', t)).body.emailEnabled).toBe(true);
    await call(request, 'PUT', '/notifications/preferences', t, { emailEnabled: false });
    expect((await call(request, 'GET', '/notifications/preferences', t)).body.emailEnabled).toBe(false);
    const count = async () => (await call(request, 'GET', '/email-logs?size=100', hr)).body.content.filter((x: any) => x.recipient === email).length;
    const before = await count();
    const l = await call(request, 'POST', '/leave-requests?submit=true', t, { leaveTypeId: 3, unit: 'FULL_DAY', startDate: '2027-01-13', endDate: '2027-01-13', reason: 'opt-out' });
    await call(request, 'POST', `/leave-requests/${l.body.id}/approve`, lead, { reason: 'ok' });
    await new Promise((r) => setTimeout(r, 15_000));
    expect(await count()).toBe(before);
    const notes = await call(request, 'GET', '/notifications?size=5', t);
    expect(notes.body.content.some((n: any) => /duyệt/i.test(n.title))).toBe(true);
    await call(request, 'PUT', '/notifications/preferences', t, { emailEnabled: true });
    const l2 = await call(request, 'POST', '/leave-requests?submit=true', t, { leaveTypeId: 3, unit: 'FULL_DAY', startDate: '2027-01-14', endDate: '2027-01-14', reason: 'bật lại' });
    await call(request, 'POST', `/leave-requests/${l2.body.id}/approve`, lead, { reason: 'ok' });
    expect(await waitEmail(request, email, 'Đơn nghỉ được duyệt')).not.toBeNull();
  });

  test('EM-23: Mailpit (hộp thư giả) nhận được thư (bỏ qua nếu không chạy Mailpit)', async ({ request }) => {
    const r = await request.get(`${MAILPIT}/api/v1/messages?limit=50`, { failOnStatusCode: false }).catch(() => null);
    test.skip(!r || r.status() !== 200, 'Mailpit không chạy');
    const d = await r!.json();
    expect(d.total).toBeGreaterThan(0);
    expect(d.messages.some((m: any) => /Đơn nghỉ/.test(m.Subject))).toBe(true);
  });
});

test.describe('Mã hóa dữ liệu nhạy cảm (CCCD, số tài khoản)', () => {
  const mk = (extra: Record<string, unknown> = {}) => {
    const u = uniq();
    return { code: `EC${u}`, fullName: 'Mã Hóa Thử', employeeType: 'FULL_TIME', hireDate: '2026-11-02', wageRegion: 'REGION_I', departmentId: 3, jobTitleId: 7, workEmail: `ec${u}@hnqmedia.example`, ...extra };
  };

  test('ENC-01/04: tạo nhân viên có CCCD và số tài khoản; HR xem được giá trị gốc', async ({ request }) => {
    const hr = await login(request, USERS.hr);
    const nid = `079${uniq().padStart(9, '3').slice(-9)}`;
    const bank = `9${uniq().padStart(11, '7').slice(-11)}`;
    const c = await call(request, 'POST', '/employees', hr, mk({ nationalId: nid, bankName: 'VCB', bankAccountNo: bank }));
    expect(c.status).toBe(201);
    expect(c.body.nationalId).toBe(nid);
    expect(c.body.bankAccountNo).toBe(bank);
    const d = await call(request, 'GET', `/employees/${c.body.summary.id}`, hr);
    expect(d.body.nationalId).toBe(nid);
    // trùng CCCD vẫn bị chặn (mã hóa xác định giữ ràng buộc duy nhất)
    expect((await call(request, 'POST', '/employees', hr, mk({ nationalId: nid }))).status).toBe(409);
  });

  test('ENC-05..08/18: phạm vi hiển thị — chủ hồ sơ thấy CCCD 12 số; Manager/Admin/danh sách không thấy', async ({ request }) => {
    const emp = await call(request, 'GET', '/employees/9', await login(request, USERS.emp));
    expect(emp.body.nationalId).toMatch(/^\d{12}$/);
    const mgr = await call(request, 'GET', '/employees/10', await login(request, USERS.lead));
    expect(mgr.body.nationalId).toBeNull();
    const adm = await call(request, 'GET', '/employees/10', await login(request, USERS.admin));
    expect(adm.body.nationalId ?? null).toBeNull();
    const list = await call(request, 'GET', '/employees?size=10', await login(request, USERS.hr));
    expect(list.body.content.every((x: any) => !('nationalId' in x) && !('bankAccountNo' in x))).toBe(true);
  });

  test('ENC-10..15: sửa CCCD, sửa trường khác không hỏng CCCD, audit không lộ, hợp đồng in có CCCD, định dạng sai bị chặn', async ({ request }) => {
    const hr = await login(request, USERS.hr);
    const nid = `079${uniq().padStart(9, '4').slice(-9)}`;
    const bank = `8${uniq().padStart(11, '5').slice(-11)}`;
    const c = await call(request, 'POST', '/employees', hr, mk({ nationalId: nid, bankAccountNo: bank }));
    const id = c.body.summary.id;
    const nid2 = `079${uniq().padStart(9, '6').slice(-9)}`;
    const u1 = await call(request, 'PATCH', `/employees/${id}`, hr, { nationalId: nid2, reason: 'Đổi CCCD', version: c.body.version });
    expect(u1.body.nationalId).toBe(nid2);
    const u2 = await call(request, 'PATCH', `/employees/${id}`, hr, { fullName: 'Chỉ đổi tên', reason: 'x', version: u1.body.version });
    expect(u2.body.nationalId).toBe(nid2);
    expect(u2.body.bankAccountNo).toBe(bank);
    const aud = JSON.stringify((await call(request, 'GET', '/audit-logs?action=UPDATE_EMPLOYEE&size=5', hr)).body);
    for (const secret of [nid, nid2, bank]) expect(aud).not.toContain(secret);
    expect(aud).not.toContain('enc:v1:');
    const ct = await call(request, 'POST', '/contracts', hr, { employeeId: id, contractNo: `HD-${uniq()}`, contractType: 'INDEFINITE', startDate: '2026-11-02', signedDate: '2026-11-01', baseSalary: 12000000, decisionRef: 'QD' });
    const doc = await call(request, 'GET', `/contracts/${ct.body.id}/document`, hr);
    expect(doc.body.employee.nationalId).toBe(nid2);
    expect((await call(request, 'PATCH', `/employees/${id}`, hr, { nationalId: 'abc', reason: 'x' })).status).toBe(422);
  });
});
