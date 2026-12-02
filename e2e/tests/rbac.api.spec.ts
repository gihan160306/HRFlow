import { test, expect } from '@playwright/test';
import { USERS, call, login } from './helpers';

type Who = keyof typeof USERS;

/** Ma trận phân quyền: [phương thức, đường dẫn, vai trò -> mã HTTP mong đợi]. */
const MATRIX: Array<[string, string, Partial<Record<Who, number | number[]>>]> = [
  ['GET', '/employees?size=1', { hr: 200, lead: 200, admin: 200, emp: 403, kiosk: 403 }],
  ['GET', '/employees/options', { hr: 200, lead: 200, emp: 403, kiosk: 403 }],
  ['GET', '/employees/12', { hr: 200, emp: 404, kiosk: 403 }],
  ['GET', '/employees/12/salaries', { hr: 200, emp: 404, lead: 404, admin: 404 }],
  ['GET', '/employees/12/dependents', { hr: 200, emp: 404, lead: 404 }],
  ['GET', '/employees/12/insurance-profiles', { hr: 200, emp: 404, lead: 404 }],
  ['GET', '/employees/12/tax-profiles', { hr: 200, emp: 404, lead: 404 }],
  ['GET', '/employees/9/salaries', { emp: 200, hr: 200 }],
  ['GET', '/contracts', { hr: 200, emp: 200, admin: 403, kiosk: 403 }],
  ['GET', '/departments', { hr: 200, emp: 200, admin: 200 }],
  ['GET', '/accounts', { admin: 200, hr: 403, emp: 403, lead: 403 }],
  ['GET', '/grants', { admin: 200, hr: 403, emp: 403 }],
  ['GET', '/account-requests', { admin: 200, hr: 200, emp: 403, lead: 403 }],
  ['GET', '/password-reset-requests', { admin: 200, hr: 200, emp: 403, lead: 403, kiosk: 403 }],
  ['GET', '/attendance/photo-reviews', { hr: 200, admin: 403, emp: 403, lead: 403, kiosk: 403 }],
  ['GET', '/attendance/photo-reviews/report', { hr: 200, admin: 403, emp: 403, lead: 403, kiosk: 403 }],
  ['GET', '/approval-routes', { admin: 200, hr: 200, emp: 403 }],
  ['GET', '/audit-logs?size=1', { admin: 200, hr: 200, emp: 403, lead: 403, finance: 403 }],
  ['GET', '/job-runs', { admin: 200, hr: 200, emp: 403 }],
  ['GET', '/email-logs?size=1', { admin: 200, hr: 200, emp: 403, lead: 403 }],
  ['GET', '/attendance/today', { emp: [200, 204], hr: [200, 204], admin: 403, kiosk: 403 }],
  ['GET', '/attendance/my-qr', { emp: 200, admin: 403, kiosk: 403 }],
  ['GET', '/attendance/review?year=2026&month=11', { hr: 200, lead: 200, emp: 403, admin: 403 }],
  ['GET', '/attendance/timesheet?year=2026&month=11', { emp: 200, admin: 403 }],
  ['GET', '/leave-requests/me', { emp: 200, admin: 403, kiosk: 403 }],
  ['GET', '/leave-requests', { hr: 200, lead: 200, emp: 403 }],
  ['GET', '/leave-requests/inbox', { lead: 200, emp: 200, admin: 403 }],
  ['GET', '/leave-balances', { hr: 200, emp: 403, lead: 403 }],
  ['GET', '/leave-balances/me', { emp: 200, admin: 403 }],
  ['GET', '/ot-schedules', { hr: 200, lead: 200, emp: 200, admin: 403 }],
  ['GET', '/ot-registrations', { hr: 200, lead: 200, emp: 403 }],
  ['GET', '/ot-unscheduled', { hr: 200, emp: 200, admin: 403 }],
  ['GET', '/income-items', { hr: 200, emp: 200, admin: 403 }],
  ['GET', '/sales-revenues', { hr: 200, emp: 200, admin: 403 }],
  ['GET', '/payroll/periods', { hr: 200, finance: 200, director: 200, emp: 403, admin: 403, lead: 403 }],
  ['GET', '/payroll/periods/4', { hr: 200, finance: 200, emp: 403, admin: 403 }],
  ['GET', '/payroll/periods/4/lines', { finance: 200, hr: 200, director: 200, lead: 403, emp: 403, admin: 403 }],
  ['GET', '/payroll/periods/4/audit', { finance: 200, emp: 403, admin: 403 }],
  ['GET', '/payroll/periods/4/export', { finance: 200, hr: 200, director: 403, lead: 403, emp: 403, admin: 403 }],
  ['GET', '/payroll/periods/4/precheck', { hr: 200, finance: 200, emp: 403 }],
  ['GET', '/payroll/adjustments', { hr: 200, finance: 200, emp: 403, admin: 403 }],
  ['GET', '/parameters', { hr: 200, finance: 200, admin: 200, emp: 403, lead: 403 }],
  ['GET', '/payslips/me', { emp: 200, hr: 200, admin: 403, kiosk: 403 }],
  ['GET', '/dashboard/summary', { emp: 200, hr: 200, admin: 200, finance: 200 }],
  ['GET', '/reports/headcount', { hr: 200, lead: 200, admin: 200, emp: 403 }],
  ['GET', '/reports/ot-hours?year=2026', { hr: 200, lead: 200, emp: 403, admin: 403 }],
  ['GET', '/reports/payroll-fund?year=2026', { finance: 200, hr: 200, lead: 403, emp: 403, admin: 403 }],
  ['GET', '/reports/headcount/export', { hr: 200, emp: 403 }],
  ['GET', '/reports/payroll-fund/export?year=2026', { finance: 200, lead: 403, emp: 403, admin: 403 }],
  ['GET', '/notifications', { emp: 200, hr: 200, admin: 200, kiosk: 403 }],
  ['GET', '/kiosk/me', { kiosk: 200, hr: 403, emp: 403, admin: 403 }],
  ['POST', '/employees', { emp: 403, admin: 403, lead: 403, kiosk: 403 }],
  ['POST', '/departments', { emp: 403, admin: 403, lead: 403 }],
  ['POST', '/contracts', { emp: 403, admin: 403, lead: 403 }],
  ['POST', '/accounts', { hr: 403, emp: 403, lead: 403 }],
  ['POST', '/grants', { hr: 403, emp: 403 }],
  ['POST', '/payroll/periods', { emp: 403, admin: 403, lead: 403, director: 403 }],
  ['POST', '/payroll/periods/4/lock', { hr: 403, emp: 403, admin: 403, director: 403 }],
  ['POST', '/payroll/periods/4/approve', { hr: 403, emp: 403, admin: 403, finance: 403 }],
  ['POST', '/payroll/periods/1/close-timesheet', { emp: 403, admin: 403, director: 403, lead: 403 }],
  ['POST', '/parameters', { emp: 403, admin: 403, lead: 403, finance: 403 }],
  ['POST', '/tax-brackets', { emp: 403, admin: 403, lead: 403 }],
  ['POST', '/holidays', { emp: 403, admin: 403, lead: 403 }],
  ['POST', '/attendance-points', { emp: 403, admin: 403, lead: 403 }],
  ['POST', '/leave-balances/adjust', { emp: 403, lead: 403, admin: 403 }],
  ['POST', '/income-items', { emp: 403, lead: 403, admin: 403 }],
  ['POST', '/kiosk/scan', { emp: 403, hr: 403, admin: 403 }],
];

test.describe('Ma trận phân quyền vai trò × API', () => {
  for (const [method, path, expected] of MATRIX) {
    for (const [who, status] of Object.entries(expected) as [Who, number | number[]][]) {
      test(`PM: ${who} ${method} ${path.split('?')[0]} -> ${Array.isArray(status) ? status.join('/') : status}`, async ({ request }) => {
        const token = await login(request, USERS[who]);
        // POST dùng body rỗng: với ca bị chặn quyền (403) lỗi quyền phải đến trước lỗi dữ liệu
        const payload = method === 'POST' && path === '/payroll/periods' ? { year: 2026, month: 12, payDate: '2026-12-05' } : method === 'POST' ? {} : undefined;
        const r = await call(request, method as any, path, token, payload);
        const ok = Array.isArray(status) ? status : [status];
        expect(ok, `${who} ${method} ${path} -> ${r.status} ${JSON.stringify(r.body)?.slice(0, 160)}`).toContain(r.status);
      });
    }
  }

  test('PM-NOAUTH: mọi API nghiệp vụ không có token -> 401', async ({ request }) => {
    for (const [, path] of MATRIX.filter(([m]) => m === 'GET').slice(0, 25)) {
      expect((await call(request, 'GET', path, null)).status, path).toBe(401);
    }
  });
});
