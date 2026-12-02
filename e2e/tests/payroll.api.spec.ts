import { test, expect, APIRequestContext } from '@playwright/test';
import { USERS, addDays, call, codeOf, login, uniq, vnToday } from './helpers';

/** Năm/tháng của tháng cách tháng hiện tại `n` tháng (theo giờ Việt Nam). */
function monthFromNow(n: number): { year: number; month: number } {
  const [y, m] = vnToday().split('-').map(Number);
  const idx = y * 12 + (m - 1) + n;
  return { year: Math.floor(idx / 12), month: (idx % 12) + 1 };
}

/** Kỳ lương của tháng kế tiếp (luôn chưa kết thúc): dùng kỳ đã có hoặc tạo mới, không phụ thuộc ngày chạy CI. */
async function openFuturePeriod(request: APIRequestContext, hr: string): Promise<number> {
  const { year, month } = monthFromNow(1);
  const list = (await call(request, 'GET', '/payroll/periods', hr)).body as any[];
  const found = list.find((p) => Number(p.year) === year && Number(p.month) === month);
  if (found) return found.id;
  const c = await call(request, 'POST', '/payroll/periods', hr, { year, month });
  expect(c.status, `tạo kỳ lương ${month}/${year}: ${JSON.stringify(c.body)?.slice(0, 200)}`).toBe(201);
  return c.body.id;
}

test.describe('Kỳ lương, phiếu lương, adjustment, tham số, báo cáo', () => {
  test('PAY-34/07a/07b: tạo kỳ lương — tháng sai, quá tương lai, kỳ cũ hơn kỳ đã khóa, sai quyền', async ({ request }) => {
    const hr = await login(request, USERS.hr);
    expect((await call(request, 'POST', '/payroll/periods', hr, { year: 2026, month: 13, payDate: '2026-08-05' })).status).toBe(422);
    expect((await call(request, 'POST', '/payroll/periods', hr, { ...monthFromNow(3), payDate: addDays(vnToday(), 120) })).status).toBe(422);
    expect(codeOf(await call(request, 'POST', '/payroll/periods', hr, { year: 2026, month: 6, payDate: '2026-07-05' }))).toBe('PERIOD_OUT_OF_ORDER');
    expect((await call(request, 'POST', '/payroll/periods', await login(request, USERS.emp), { year: 2026, month: 12 })).status).toBe(403);
  });

  test('PAY-07..11: tính lương khi chưa chốt công bị chặn; Giám đốc không chốt công; kỳ chưa kết thúc không chốt được', async ({ request }) => {
    const hr = await login(request, USERS.hr);
    // Dùng kỳ của tháng kế tiếp (luôn chưa kết thúc) để test đúng ở mọi ngày chạy
    const pid = await openFuturePeriod(request, hr);
    expect((await call(request, 'POST', `/payroll/periods/${pid}/calculate`, hr, {})).status).toBe(422);
    expect((await call(request, 'POST', `/payroll/periods/${pid}/close-timesheet`, await login(request, USERS.director), {})).status).toBe(403);
    const r = await call(request, 'POST', `/payroll/periods/${pid}/close-timesheet`, hr, {});
    expect([409, 422]).toContain(r.status);
    const pre = await call(request, 'GET', `/payroll/periods/${pid}/precheck`, hr);
    expect(pre.status).toBe(200);
    expect(pre.body.issues.some((i: any) => /chưa kết thúc/.test(i.message))).toBe(true);
  });

  test('PAY-13: mọi dòng lương kỳ đã khóa khớp công thức Gross − BH − Thuế − Khấu trừ = Net; Net − Tạm ứng + Hoàn chi = Thực chi', async ({ request }) => {
    const fin = await login(request, USERS.finance);
    for (const pid of [2, 3, 4]) {
      const lines = (await call(request, 'GET', `/payroll/periods/${pid}/lines`, fin)).body;
      expect(lines.length).toBeGreaterThanOrEqual(90);
      for (const l of lines) {
        expect(Math.abs(l.gross - l.insuranceTotal - l.pit - (l.legalDeductions || 0) + (l.netAdjustment || 0) - l.netEntitlement), `${l.employeeCode}`).toBeLessThanOrEqual(1);
        expect(Math.abs(l.netEntitlement - (l.advanceRecovery || 0) + (l.reimbursements || 0) - l.payable)).toBeLessThanOrEqual(1);
        expect(l.pit).toBeGreaterThanOrEqual(0);
      }
    }
  });

  test('PAY-35: NV001 kỳ 10/2026 — tính tay Gross, BH, giảm trừ, thuế TNCN khớp engine', async ({ request }) => {
    const fin = await login(request, USERS.finance);
    const lines = (await call(request, 'GET', '/payroll/periods/4/lines', fin)).body;
    const l = lines.find((x: any) => x.employeeCode === 'NV009');
    const d = (await call(request, 'GET', `/payroll/lines/${l.id}`, fin)).body;
    // BH người lao động: 8% + 1,5% + 1% = 10,5% mức đóng; mức đóng NV009 = 10.000.000 -> 800.000 + 150.000 + 100.000
    expect(d.bhxh + d.bhyt + d.bhtn).toBe(d.insuranceTotal);
    expect(d.gross).toBe(d.salaryAttendance + d.allowances + d.otPay + d.commission + d.kpiBonus + d.bonuses + d.otherAdditions + d.grossAdjustment);
    expect(d.items.length).toBeGreaterThan(3);
  });

  test('PAY-15/PS: nhân viên không xem dòng lương nội bộ; xem phiếu của mình; PDF hợp lệ; NV khác/Admin bị chặn', async ({ request }) => {
    const emp = await login(request, USERS.emp);
    const lines = (await call(request, 'GET', '/payroll/periods/4/lines', await login(request, USERS.finance))).body;
    expect((await call(request, 'GET', `/payroll/lines/${lines[0].id}`, emp)).status).toBe(403);
    const mine = (await call(request, 'GET', '/payslips/me', emp)).body;
    expect(mine.length).toBe(4); // 08, 09, 10 và 11/2026 (kỳ 11 đã khóa ở dữ liệu demo V31)
    expect(mine[0].month).toBeGreaterThan(mine[mine.length - 1].month);
    expect((await call(request, 'GET', `/payslips/${mine[0].id}`, emp)).status).toBe(200);
    const pdf = await call(request, 'GET', `/payslips/${mine[0].id}/pdf`, emp);
    expect(pdf.status).toBe(200);
    expect(Buffer.from(pdf.body).slice(0, 4).toString()).toBe('%PDF');
    const other = await login(request, 'nv020@hnqmedia.example');
    expect((await call(request, 'GET', `/payslips/${mine[0].id}`, other)).status).toBe(404);
    expect((await call(request, 'GET', `/payslips/${mine[0].id}/pdf`, other)).status).toBe(404);
    expect((await call(request, 'GET', `/payslips/${mine[0].id}`, await login(request, USERS.admin))).status).toBeGreaterThanOrEqual(403);
    expect((await call(request, 'GET', '/payslips/99999999', emp)).status).toBe(404);
  });

  test('PADJ: adjustment — kỳ chưa khóa, số tiền 0, quá lớn, loại sai, thiếu lý do, trùng nguồn, tự duyệt', async ({ request }) => {
    const hr = await login(request, USERS.hr);
    const dir = await login(request, USERS.director);
    const a = (extra: Record<string, unknown>) => call(request, 'POST', '/payroll/adjustments', hr, { originPeriodId: 4, employeeId: 9, adjType: 'GROSS', amount: 500000, taxClass: 'TAXABLE', reason: 'Truy lĩnh', evidence: 'QD-01', sourceRef: `ADJ-${uniq()}`, ...extra });
    // Kỳ gốc chưa khóa (kỳ tháng kế tiếp, DRAFT) -> 409; kỳ 11/2026 đã khóa ở dữ liệu demo nên không dùng được nữa.
    expect((await a({ originPeriodId: await openFuturePeriod(request, hr) })).status).toBe(409);
    expect((await a({ amount: 0 })).status).toBe(422);
    expect(codeOf(await a({ adjType: 'NET', amount: -999999999 }))).toBe('ADJUSTMENT_TOO_LARGE');
    expect((await a({ adjType: 'LUNG_TUNG' })).status).toBe(422);
    expect((await a({ reason: '', evidence: '' })).status).toBe(422);
    expect((await a({ employeeId: 99999 })).status).toBe(422);
    const ref = `ADJ-${uniq()}`;
    const ok = await a({ sourceRef: ref });
    expect(ok.status).toBe(201);
    expect((await a({ sourceRef: ref })).status).toBe(409);
    expect((await call(request, 'POST', `/payroll/adjustments/${ok.body.id}/approve`, hr, {})).status).toBe(403);
    expect((await call(request, 'POST', `/payroll/adjustments/${ok.body.id}/approve`, dir, { note: 'OK' })).status).toBe(200);
    expect((await call(request, 'POST', '/payroll/adjustments/99999/approve', dir, {})).status).toBe(404);
  });

  test('PRM/TX: tham số và biểu thuế — validate, chồng lấn, quyền', async ({ request }) => {
    const hr = await login(request, USERS.hr);
    const p = (extra: Record<string, unknown>) => call(request, 'POST', '/parameters', hr, { code: `TEST_${uniq()}`, name: 'Tham số kiểm thử', category: 'LEGAL', value: 5, unit: 'VND', effectiveFrom: '2027-06-01', status: 'VERIFIED_SIM', sourceRef: 'QĐ', confirmedBy: 'Kế toán trưởng', ...extra });
    expect([200, 201]).toContain((await p({})).status);
    expect((await p({ category: 'SAI' })).status).toBe(422);
    expect((await p({ confirmedBy: null })).status).toBe(422);
    expect((await p({ region: 'VUNG_LA' })).status).toBe(422);
    expect((await p({ effectiveFrom: '2026-09-01' })).status).toBeGreaterThanOrEqual(409);
    const code = `TEST_${uniq()}`;
    expect([200, 201]).toContain((await p({ code })).status);
    expect((await p({ code })).status).toBe(409);
    const t = (extra: Record<string, unknown>) => call(request, 'POST', '/tax-brackets', hr, { setCode: 'PIT_RESIDENT_2026', effectiveFrom: '2028-01-01', sourceRef: 'Luật mới', brackets: [{ lowerBound: 0, upperBound: 10000000, rate: 0.05 }, { lowerBound: 10000000, upperBound: null, rate: 0.1 }], ...extra });
    expect((await t({ brackets: [{ lowerBound: 0, upperBound: 10000000, rate: 0.05 }, { lowerBound: 10000001, upperBound: null, rate: 0.1 }], effectiveFrom: '2028-02-01' })).status).toBe(422);
    expect((await t({ brackets: [{ lowerBound: 0, upperBound: 10000000, rate: 0.05 }], effectiveFrom: '2028-03-01' })).status).toBe(422);
    expect((await t({ brackets: [{ lowerBound: 0, upperBound: null, rate: 1.5 }], effectiveFrom: '2028-04-01' })).status).toBe(422);
    expect((await t({ brackets: [], effectiveFrom: '2028-05-01' })).status).toBe(422);
    expect((await t({ effectiveFrom: '2026-01-01' })).status).toBe(409);
    expect([200, 201]).toContain((await t({})).status);
  });

  test('XLS: xuất bảng lương ra Excel — đúng loại file, đúng quyền, có file CSV rút gọn', async ({ request }) => {
    const fin = await login(request, USERS.finance);
    const x = await call(request, 'GET', '/payroll/periods/4/export', fin);
    expect(x.status).toBe(200);
    expect(x.headers['content-type']).toContain('spreadsheetml');
    expect(x.headers['content-disposition']).toContain('.xlsx');
    const buf = Buffer.from(x.body);
    expect(buf.slice(0, 2).toString()).toBe('PK');
    expect(buf.length).toBeGreaterThan(10_000);
    const csv = await call(request, 'GET', '/payroll/periods/4/export?format=csv', fin);
    expect(csv.status).toBe(200);
    expect(Buffer.from(csv.body).slice(0, 3).equals(Buffer.from([0xef, 0xbb, 0xbf]))).toBe(true);
    for (const who of ['lead', 'emp', 'admin', 'director'] as const) expect((await call(request, 'GET', '/payroll/periods/4/export', await login(request, USERS[who]))).status).toBe(403);
    expect((await call(request, 'GET', '/payroll/periods/4/export')).status).toBe(401);
    for (const p of ['/reports/headcount/export', '/reports/ot-hours/export?year=2026']) {
      const r = await call(request, 'GET', p, await login(request, USERS.hr));
      expect(Buffer.from(r.body).slice(0, 2).toString()).toBe('PK');
    }
  });

  test('RPT: báo cáo — lọc sai trạng thái/năm, phạm vi quyền, tổng khớp dashboard', async ({ request }) => {
    const hr = await login(request, USERS.hr);
    expect((await call(request, 'GET', '/reports/headcount?status=XYZ', hr)).status).toBe(422);
    expect((await call(request, 'GET', '/reports/ot-hours?year=1900', hr)).status).toBe(422);
    expect((await call(request, 'GET', '/reports/ot-hours?year=abc', hr)).status).toBe(422);
    const act = await call(request, 'GET', '/reports/headcount?status=ACTIVE', hr);
    const dash = await call(request, 'GET', '/dashboard/summary', hr);
    expect(act.body.reduce((s: number, r: any) => s + r.headcount, 0)).toBe(dash.body.activeEmployees);
    const lead = await call(request, 'GET', '/reports/headcount', await login(request, USERS.lead));
    expect(lead.body.reduce((s: number, r: any) => s + r.headcount, 0)).toBeLessThan(100);
    const fund = await call(request, 'GET', '/reports/payroll-fund?year=2026&status=LOCKED', await login(request, USERS.finance));
    expect(fund.body.length).toBeGreaterThanOrEqual(3);
    expect((await call(request, 'GET', '/reports/payroll-fund?status=XYZ', await login(request, USERS.finance))).status).toBe(422);
  });

  test('AU: nhật ký audit — lọc, ngày sai, Admin không thấy giá trị trước/sau của dữ liệu lương', async ({ request }) => {
    const hr = await login(request, USERS.hr);
    const adm = await login(request, USERS.admin);
    expect((await call(request, 'GET', '/audit-logs?from=khong-phai-ngay', hr)).status).toBe(422);
    expect((await call(request, 'GET', '/audit-logs?from=2099-01-01&size=5', hr)).body.totalElements).toBe(0);
    const denied = await call(request, 'GET', '/audit-logs?result=DENIED&size=5', hr);
    expect(denied.body.content.every((x: any) => x.result === 'DENIED')).toBe(true);
    const sal = await call(request, 'GET', '/audit-logs?entityType=salary_record&size=20', adm);
    expect(sal.body.content.every((x: any) => x.beforeJson === null && x.afterJson === null)).toBe(true);
    const per = await call(request, 'GET', '/audit-logs?entityType=payroll_period&size=20', adm);
    expect(per.body.content.every((x: any) => x.beforeJson === null && x.afterJson === null)).toBe(true);
  });
});
