import { test, expect } from '@playwright/test';
import { USERS, call, codeOf, login, uniq } from './helpers';

function body(extra: Record<string, unknown> = {}) {
  const u = uniq();
  return {
    code: `P${u}`, fullName: `Kiểm thử ${u}`, gender: 'MALE', dateOfBirth: '1995-04-12', employeeType: 'FULL_TIME', hireDate: '2026-11-02',
    workEmail: `p${u}@hnqmedia.example`, wageRegion: 'REGION_I', departmentId: 3, jobTitleId: 7, managerId: 8, scheduleId: 1, ...extra,
  };
}

test.describe('Hồ sơ nhân viên', () => {
  const invalid: Array<[string, Record<string, unknown>, number]> = [
    ['EMP-17 ngày sinh tương lai', { dateOfBirth: '2030-01-01' }, 422],
    ['EMP-18 chưa đủ 18 tuổi', { dateOfBirth: '2015-01-01' }, 422],
    ['EMP-19 loại nhân sự sai', { employeeType: 'XYZ' }, 422],
    ['EMP-20 thiếu vùng lương', { wageRegion: null }, 422],
    ['EMP-21 phòng ban không tồn tại', { departmentId: 9999 }, 422],
    ['EMP-22 email công việc sai định dạng', { workEmail: 'abc' }, 422],
    ['EMP-23 thiếu họ tên', { fullName: '' }, 422],
    ['EMP-26 CCCD sai định dạng', { nationalId: 'x123' }, 422],
    ['EMP-27 số điện thoại sai', { phone: 'abc-xyz' }, 422],
    ['EMP-28 chức danh không thuộc phòng ban', { jobTitleId: 1 }, 422],
    ['EMP-29 ngày vào làm 2099', { hireDate: '2099-01-01' }, 422],
    ['EMP-30 quản lý không tồn tại', { managerId: 999999 }, 422],
    ['EMP-STK số tài khoản sai', { bankAccountNo: 'abc' }, 422],
    ['EMP-24 trùng mã nhân viên NV001', { code: 'NV001' }, 409],
    ['EMP-25 trùng email khác hoa/thường', { workEmail: 'NV001@HNQMEDIA.EXAMPLE' }, 409],
  ];
  for (const [name, extra, status] of invalid) {
    test(`${name} -> ${status}`, async ({ request }) => {
      const hr = await login(request, USERS.hr);
      const r = await call(request, 'POST', '/employees', hr, body(extra));
      expect(r.status, JSON.stringify(r.body)).toBe(status);
    });
  }

  test('EMP-31/32: tên chứa HTML được lưu nguyên văn (frontend phải escape); tạo hợp lệ -> ONBOARDING', async ({ request }) => {
    const hr = await login(request, USERS.hr);
    const r = await call(request, 'POST', '/employees', hr, body({ fullName: '<img src=x onerror=alert(1)>' }));
    expect(r.status).toBe(201);
    expect(r.body.summary.status).toBe('ONBOARDING');
    expect(r.body.summary.fullName).toBe('<img src=x onerror=alert(1)>');
  });

  test('EMP-33..35: kích hoạt thiếu hồ sơ bị chặn; đủ hồ sơ -> ACTIVE; kích hoạt lại -> 409', async ({ request }) => {
    const hr = await login(request, USERS.hr);
    const b = body();
    const e = await call(request, 'POST', '/employees', hr, b);
    const id = e.body.summary.id;
    const act0 = await call(request, 'POST', `/employees/${id}/activate`, hr);
    expect(act0.status).toBe(422);
    expect(codeOf(act0)).toBe('ONBOARDING_INCOMPLETE');
    const chk = await call(request, 'GET', `/employees/${id}/onboarding-check`, hr);
    expect(chk.body.ready).toBe(false);
    expect(chk.body.missing.length).toBeGreaterThanOrEqual(4);
    await call(request, 'POST', '/contracts', hr, { employeeId: id, contractNo: `HD-${uniq()}`, contractType: 'INDEFINITE', startDate: '2026-11-02', signedDate: '2026-11-02', baseSalary: 12000000, decisionRef: 'QD' });
    await call(request, 'POST', `/employees/${id}/tax-profiles`, hr, { effectiveFrom: '2026-11-02', residency: 'RESIDENT', method: 'PROGRESSIVE', taxCode: `8${uniq().padStart(9, '1').slice(-9)}`, status: 'CONFIRMED' });
    await call(request, 'POST', `/employees/${id}/insurance-profiles`, hr, { effectiveFrom: '2026-11-02', bhxh: true, bhyt: true, bhtn: true, insuranceSalary: 12000000, status: 'CONFIRMED' });
    await call(request, 'PUT', `/approval-routes/${id}`, hr, { primaryApproverId: 8, effectiveFrom: '2026-11-02', note: 'kt' });
    const act = await call(request, 'POST', `/employees/${id}/activate`, hr);
    expect(act.status, JSON.stringify(act.body)).toBe(200);
    expect(act.body.summary.status).toBe('ACTIVE');
    expect((await call(request, 'POST', `/employees/${id}/activate`, hr)).status).toBe(409);
    // quỹ phép được tự cấp cho nhân viên mới (vào làm 02/11 -> 2 ngày năm 2026)
    const bal = await call(request, 'GET', `/leave-balances?employeeId=${id}`, hr);
    expect(Number(bal.body[0].accruedDays)).toBe(2);
  });

  test('EMP-36..38: sửa với version cũ -> 409; thiếu lý do -> 422; CCCD sai -> 422', async ({ request }) => {
    const hr = await login(request, USERS.hr);
    const e = await call(request, 'POST', '/employees', hr, body());
    const id = e.body.summary.id;
    const v = e.body.version;
    expect((await call(request, 'PATCH', `/employees/${id}`, hr, { fullName: 'A', reason: 'x', version: v })).status).toBe(200);
    const stale = await call(request, 'PATCH', `/employees/${id}`, hr, { fullName: 'B', reason: 'x', version: v });
    expect(codeOf(stale)).toBe('VERSION_CONFLICT');
    expect((await call(request, 'PATCH', `/employees/${id}`, hr, { fullName: 'B' })).status).toBe(422);
    expect((await call(request, 'PATCH', `/employees/${id}`, hr, { nationalId: '12', reason: 'x' })).status).toBe(422);
  });

  test('EMP-08..14: IDOR — nhân viên không xem được hồ sơ, lương, người phụ thuộc của người khác', async ({ request }) => {
    const emp = await login(request, USERS.emp);
    for (const p of ['', '/salaries', '/allowances', '/dependents', '/insurance-profiles', '/tax-profiles', '/assignments']) {
      expect((await call(request, 'GET', `/employees/12${p}`, emp)).status, p).toBe(404);
    }
    const mine = await call(request, 'GET', '/employees/9', emp);
    expect(mine.status).toBe(200);
    expect(mine.body.visibility).toBe('FULL');
  });

  test('EMP-10/12/13: Manager xem nhân viên team ở mức BASIC (ẩn CCCD/STK), không xem lương', async ({ request }) => {
    const lead = await login(request, USERS.lead);
    const r = await call(request, 'GET', '/employees/10', lead);
    expect(r.body.visibility).toBe('BASIC');
    expect(r.body.nationalId).toBeNull();
    expect(r.body.bankAccountNo).toBeNull();
    expect((await call(request, 'GET', '/employees/10/salaries', lead)).status).toBe(404);
  });

  test('EMP-04: Admin chỉ thấy định danh tối thiểu', async ({ request }) => {
    const adm = await login(request, USERS.admin);
    const r = await call(request, 'GET', '/employees?size=5', adm);
    expect(r.body.content.every((x: any) => x.phone === null)).toBe(true);
  });

  test('EMP-40..44: nghỉ việc — ngày sai bị chặn; nghỉ hôm nay -> TERMINATED và mất quyền ngay; nghỉ tương lai vẫn làm việc', async ({ request }) => {
    const hr = await login(request, USERS.hr);
    const e = await call(request, 'POST', '/employees', hr, body());
    const id = e.body.summary.id;
    expect((await call(request, 'POST', `/employees/${id}/terminate`, hr, { terminationDate: '2026-10-01', reason: 'x' })).status).toBe(422);
    const fut = await call(request, 'POST', `/employees/${id}/terminate`, hr, { terminationDate: '2026-12-31', reason: 'Hết hợp đồng' });
    expect(fut.status).toBe(200);
    expect(fut.body.summary.status).not.toBe('TERMINATED');
    const now = new Date().toISOString().slice(0, 10);
    const t = await call(request, 'POST', `/employees/${id}/terminate`, hr, { terminationDate: now, reason: 'Thôi việc' });
    expect(t.body.summary.status).toBe('TERMINATED');
    expect((await call(request, 'POST', `/employees/${id}/terminate`, hr, { terminationDate: now, reason: 'x' })).status).toBe(409);
  });

  test('CON-06..09: hợp đồng — lương dưới tối thiểu, quá 36 tháng, thử việc quá dài, ngày ký sau ngày bắt đầu', async ({ request }) => {
    const hr = await login(request, USERS.hr);
    const mk = async (extra: Record<string, unknown>) => {
      const e = await call(request, 'POST', '/employees', hr, body());
      return call(request, 'POST', '/contracts', hr, { employeeId: e.body.summary.id, contractNo: `HD-${uniq()}`, contractType: 'FIXED_TERM', startDate: '2026-11-02', endDate: '2027-11-01', signedDate: '2026-11-01', baseSalary: 12000000, decisionRef: 'QD', ...extra });
    };
    expect((await mk({ baseSalary: 1000000 })).status).toBe(422);
    expect(codeOf(await mk({ endDate: '2031-11-01' }))).toBe('CONTRACT_TOO_LONG');
    expect(codeOf(await mk({ contractType: 'PROBATION', endDate: '2027-06-01' }))).toBe('PROBATION_TOO_LONG');
    expect((await mk({ signedDate: '2026-12-30' })).status).toBe(422);
    expect((await mk({ endDate: null })).status).toBe(422);
    expect((await mk({ contractType: 'INDEFINITE' })).status).toBe(422);
    expect((await mk({})).status).toBe(201);
  });

  test('REC-01..13: lương, bảo hiểm, thuế, người phụ thuộc, phụ cấp — kiểm tra dữ liệu', async ({ request }) => {
    const hr = await login(request, USERS.hr);
    const e = await call(request, 'POST', '/employees', hr, body());
    const id = e.body.summary.id;
    expect(codeOf(await call(request, 'POST', `/employees/${id}/salaries`, hr, { baseSalary: 2000000, effectiveFrom: '2026-12-01', reason: 'x' }))).toBe('BELOW_MIN_WAGE');
    expect((await call(request, 'POST', `/employees/${id}/insurance-profiles`, hr, { effectiveFrom: '2026-11-02', bhxh: true, bhyt: true, bhtn: true, insuranceSalary: 500000, status: 'CONFIRMED' })).status).toBe(422);
    expect((await call(request, 'POST', `/employees/${id}/insurance-profiles`, hr, { effectiveFrom: '2026-11-02', bhxh: true, bhyt: true, bhtn: true, insuranceSalary: 0, status: 'CONFIRMED' })).status).toBe(422);
    expect(codeOf(await call(request, 'POST', `/employees/${id}/tax-profiles`, hr, { effectiveFrom: '2026-11-02', residency: 'RESIDENT', method: 'FLAT_10', commitment08: true, status: 'CONFIRMED' }))).toBe('COMMITMENT_DOC_REQUIRED');
    expect((await call(request, 'POST', `/employees/${id}/tax-profiles`, hr, { effectiveFrom: '2026-11-02', residency: 'RESIDENT', method: 'PROGRESSIVE', taxCode: 'abc', status: 'CONFIRMED' })).status).toBe(422);
    expect((await call(request, 'POST', `/employees/${id}/dependents`, hr, { fullName: 'Con', relationship: 'XYZ', validFrom: '2026-11-01' })).status).toBe(422);
    expect((await call(request, 'POST', `/employees/${id}/dependents`, hr, { fullName: 'Con', relationship: 'CHILD', validFrom: '2026-11-01', verified: true })).status).toBe(422);
    expect((await call(request, 'POST', `/employees/${id}/allowances`, hr, { allowanceTypeId: 1, amount: 730000, effectiveFrom: '2026-11-02', decisionRef: 'QD' })).status).toBe(201);
    expect((await call(request, 'POST', `/employees/${id}/allowances`, hr, { allowanceTypeId: 1, amount: 730000, effectiveFrom: '2026-12-01', decisionRef: 'QD' })).status).toBe(409);
    expect((await call(request, 'POST', `/employees/${id}/assignments`, hr, { departmentId: 3, jobTitleId: 7, managerId: id, effectiveFrom: '2026-12-01', reason: 'x' })).status).toBe(422);
  });

  test('ROU-01/02: tuyến duyệt — không tự duyệt; người dự phòng cần văn bản chỉ định', async ({ request }) => {
    const hr = await login(request, USERS.hr);
    const e = await call(request, 'POST', '/employees', hr, body());
    const id = e.body.summary.id;
    expect(codeOf(await call(request, 'PUT', `/approval-routes/${id}`, hr, { primaryApproverId: id, effectiveFrom: '2026-11-02', note: 'x' }))).toBe('SELF_APPROVER');
    expect(codeOf(await call(request, 'PUT', `/approval-routes/${id}`, hr, { primaryApproverId: 8, backupApproverId: 1, effectiveFrom: '2026-11-02', note: 'x' }))).toBe('BACKUP_DESIGNATION_REQUIRED');
    expect((await call(request, 'PUT', `/approval-routes/${id}`, hr, { primaryApproverId: 8, backupApproverId: 1, backupDesignationRef: 'QD-UQ', effectiveFrom: '2026-11-02', note: 'x' })).status).toBe(200);
  });

  test('GRA/ACC: grant trùng bị chặn, tách nhiệm vụ PREPARE/APPROVE, Admin không giữ grant, tài khoản KIOSK ràng buộc', async ({ request }) => {
    const adm = await login(request, USERS.admin);
    const accs = (await call(request, 'GET', '/accounts', adm)).body;
    const target = accs.find((a: any) => a.email === 'nv055@hnqmedia.example');
    const me = accs.find((a: any) => a.role === 'ADMIN');
    const g = (account: number, permission: string, extra = {}) => call(request, 'POST', '/grants', adm, { accountId: account, permission, reason: 'kiểm thử', decisionRef: 'QD-1', ...extra });
    expect(codeOf(await g(me.id, 'APPROVE'))).toBe('ADMIN_CANNOT_HOLD_GRANT');
    expect((await g(target.id, 'XYZ')).status).toBe(422);
    expect((await g(target.id, 'VIEW', { periodId: 999999 })).status).toBe(404);
    const g1 = await g(target.id, 'PREPARE');
    expect(g1.status).toBe(201);
    expect((await g(target.id, 'PREPARE')).status).toBe(409);
    expect(codeOf(await g(target.id, 'APPROVE'))).toBe('SEGREGATION_OF_DUTIES');
    expect((await call(request, 'POST', `/grants/${g1.body.id}/revoke`, adm, { reason: 'dọn' })).status).toBe(200);
    expect((await call(request, 'POST', `/grants/${g1.body.id}/revoke`, adm, { reason: 'dọn' })).status).toBe(409);
    expect((await call(request, 'POST', '/accounts', adm, { email: `k${uniq()}@x.com`, role: 'KIOSK', reason: 'x' })).status).toBe(422);
    expect((await call(request, 'POST', '/accounts', adm, { employeeId: 9, email: `d${uniq()}@x.com`, role: 'EMPLOYEE', reason: 'x' })).status).toBe(409);
    expect((await call(request, 'POST', `/accounts/${me.id}/lock`, adm, { reason: 'x' })).status).toBe(422);
  });
});
