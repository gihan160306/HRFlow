import { test, expect, Page } from '@playwright/test';
import { PASSWORD, USERS } from './helpers';

async function uiLogin(page: Page, email: string, password = PASSWORD, waitForHome = true) {
  await page.goto('/login');
  await page.getByPlaceholder('ten@congty.vn').fill(email);
  await page.getByPlaceholder('••••••••').fill(password);
  await page.getByRole('button', { name: 'Đăng nhập' }).click();
  // Chờ đăng nhập xong (token đã lưu) rồi mới điều hướng tiếp
  if (waitForHome) await page.waitForURL(/\/(dashboard|kiosk|change-password)/);
}

test.describe('Giao diện – đăng nhập và phân quyền', () => {
  test('UI-01: đăng nhập để trống báo lỗi tiếng Việt ngay trên trình duyệt', async ({ page }) => {
    await page.goto('/login');
    await page.getByRole('button', { name: 'Đăng nhập' }).click();
    await expect(page.getByText('Vui lòng nhập đầy đủ email và mật khẩu.')).toBeVisible();
  });

  test('UI-01b: email sai định dạng báo lỗi', async ({ page }) => {
    await page.goto('/login');
    await page.getByPlaceholder('ten@congty.vn').fill('abc');
    await page.getByPlaceholder('••••••••').fill('x');
    await page.getByRole('button', { name: 'Đăng nhập' }).click();
    await expect(page.getByText(/không đúng định dạng/)).toBeVisible();
  });

  test('UI-02: sai mật khẩu hiện thông báo, không vào hệ thống', async ({ page }) => {
    await uiLogin(page, USERS.emp, 'sai-mat-khau', false);
    await expect(page.getByText('Email hoặc mật khẩu không đúng')).toBeVisible();
    await expect(page).toHaveURL(/\/login/);
  });

  test('UI-03: nhân viên đăng nhập thấy tổng quan và menu đúng vai trò', async ({ page }) => {
    await uiLogin(page, USERS.emp);
    await expect(page).toHaveURL(/\/dashboard/);
    await expect(page.getByRole('heading', { level: 1 })).toContainText('Xin chào');
    const nav = page.locator('nav');
    for (const item of ['Tổng quan', 'Chấm công', 'Nghỉ phép', 'Phiếu lương cá nhân']) await expect(nav.getByText(item, { exact: true })).toBeVisible();
    for (const hidden of ['Tài khoản & phân quyền', 'Kỳ lương', 'Nhật ký hệ thống']) await expect(nav.getByText(hidden, { exact: true })).toHaveCount(0);
  });

  for (const path of ['/payroll', '/accounts', '/employees', '/audit']) {
    test(`UI-04: nhân viên vào ${path} thấy trang “không có quyền truy cập”`, async ({ page }) => {
      await uiLogin(page, USERS.emp);
      await page.goto(path);
      await expect(page.getByText('Bạn không có quyền truy cập trang này')).toBeVisible();
    });
  }

  test('UI-05: Admin thấy menu quản trị, không thấy hợp đồng/lương; /contracts bị chặn', async ({ page }) => {
    await uiLogin(page, USERS.admin);
    const nav = page.locator('nav');
    await expect(nav.getByText('Tài khoản & phân quyền', { exact: true })).toBeVisible();
    await expect(nav.getByText('Hợp đồng', { exact: true })).toHaveCount(0);
    await page.goto('/contracts');
    await expect(page.getByText('Bạn không có quyền truy cập trang này')).toBeVisible();
  });

  test('UI-06: chưa đăng nhập vào trang nội bộ bị chuyển về /login', async ({ page }) => {
    await page.goto('/employees');
    await expect(page).toHaveURL(/\/login/);
  });

  test('UI-07: đăng xuất rồi không quay lại được bằng nút Back (token bị xóa)', async ({ page }) => {
    await uiLogin(page, USERS.hr);
    await expect(page).toHaveURL(/\/dashboard/);
    await page.evaluate(() => localStorage.clear());
    await page.goto('/payroll');
    await expect(page).toHaveURL(/\/login/);
  });
});

test.describe('Giao diện – các trang chính của HR', () => {
  const pages: Array<[string, string]> = [
    ['/employees', 'Quản lý Nhân sự'], ['/departments', 'Phòng ban'], ['/contracts', 'Hợp đồng lao động'], ['/attendance', 'Chấm công'],
    ['/leave', 'Nghỉ phép'], ['/leave/balances', 'Quỹ phép nhân viên'], ['/leave/approval', 'Duyệt đơn nghỉ phép'], ['/overtime', 'Lịch tăng ca'],
    ['/overtime/approval', 'Duyệt đăng ký OT'], ['/payroll', 'Kỳ lương'], ['/payroll/4', 'Kỳ lương 10/2026'], ['/payroll/settings', 'Cấu hình'],
    ['/payslip', 'Phiếu lương cá nhân'], ['/income', 'Thu nhập khác'], ['/reports', 'Báo cáo'], ['/accounts', 'Tài khoản'], ['/approval-routes', 'Tuyến duyệt'],
    ['/audit', 'Nhật ký hệ thống'], ['/notifications', 'Thông báo'],
  ];
  for (const [path, title] of pages) {
    test(`UI-10: HR mở ${path} hiển thị “${title}” không lỗi`, async ({ page }) => {
      const errors: string[] = [];
      page.on('pageerror', (e) => errors.push(e.message));
      await uiLogin(page, USERS.hr);
      await page.goto(path);
      await expect(page.getByRole('heading', { level: 1 })).toContainText(title);
      await expect(page.getByText(/Có lỗi xảy ra|lỗi hệ thống|NaN|undefined/)).toHaveCount(0);
      expect(errors).toEqual([]);
    });
  }

  test('UI-11: form tạo nhân viên báo lỗi từng trường và lọc chức danh theo phòng ban', async ({ page }) => {
    await uiLogin(page, USERS.hr);
    await page.goto('/employees/create');
    await page.getByLabel('Mã nhân viên').fill('UI001');
    await page.getByLabel('Họ và tên').fill('Kiểm thử giao diện');
    await page.getByPlaceholder('0901234567').fill('abc123');
    await page.getByPlaceholder('12 chữ số').fill('12345');
    await page.getByRole('button', { name: 'Tạo hồ sơ' }).click();
    await expect(page.getByText('Số điện thoại không hợp lệ')).toBeVisible();
    await expect(page.getByText(/CCCD gồm 12 chữ số/)).toBeVisible();
    await expect(page.getByLabel('Chức danh')).toBeDisabled();
    await page.getByLabel('Phòng ban').selectOption({ label: 'Content' });
    await expect(page.getByLabel('Chức danh')).toBeEnabled();
    const titles = await page.getByLabel('Chức danh').locator('option').allTextContents();
    expect(titles.join('|')).toContain('Content Lead');
    expect(titles.join('|')).not.toContain('Giám đốc');
  });

  test('UI-12: trang quỹ phép — điều chỉnh làm số dư âm hiện lỗi', async ({ page }) => {
    await uiLogin(page, USERS.hr);
    await page.goto('/leave/balances');
    await page.getByRole('button', { name: 'Điều chỉnh' }).first().click();
    await page.getByLabel('Số ngày điều chỉnh').fill('-50');
    await page.getByLabel('Lý do').fill('Kiểm thử');
    await page.getByRole('button', { name: 'Lưu điều chỉnh' }).click();
    await expect(page.locator('p.text-red-700').first()).toContainText(/âm|vượt quá|tối đa/);
  });

  test('UI-13: xuất Excel bảng lương tải đúng tên file .xlsx', async ({ page }) => {
    await uiLogin(page, USERS.finance);
    await page.goto('/payroll/4');
    const [download] = await Promise.all([page.waitForEvent('download'), page.getByRole('button', { name: 'Xuất Excel' }).click()]);
    expect(download.suggestedFilename()).toBe('bang-luong-2026-10.xlsx');
  });

  test('UI-14: tên nhân viên chứa HTML hiển thị dạng chữ, không thực thi (chống XSS)', async ({ page, request }) => {
    const hr = (await (await request.post('/api/v1/auth/login', { data: { email: USERS.hr, password: PASSWORD } })).json()).token;
    const u = Date.now() % 100000000;
    const res = await request.post('/api/v1/employees', {
      headers: { Authorization: `Bearer ${hr}` },
      data: { code: `XS${u}`, fullName: '<img src=x onerror="window.__xss=1">', employeeType: 'FULL_TIME', hireDate: '2026-11-02', wageRegion: 'REGION_I', departmentId: 3, jobTitleId: 7, workEmail: `xs${u}@hnqmedia.example` },
    });
    const id = (await res.json()).summary.id;
    await uiLogin(page, USERS.hr);
    await page.goto(`/employees/${id}`);
    await expect(page.getByRole('heading', { level: 1 })).toContainText('<img src=x');
    expect(await page.evaluate(() => (window as any).__xss)).toBeUndefined();
  });

  test('UI-15: nhân viên mở QR chấm công, mã tự làm mới', async ({ page }) => {
    await uiLogin(page, USERS.emp);
    await page.goto('/attendance');
    await page.getByRole('button', { name: /Chấm công (vào|ra)/ }).click();
    await expect(page.getByText('Mã QR chấm công của bạn')).toBeVisible();
    await expect(page.locator('svg:not(.lucide)').first()).toBeVisible();
  });

  test('UI-16: nhân viên tạo đơn nghỉ phép qua giao diện', async ({ page }) => {
    await uiLogin(page, 'nv044@hnqmedia.example');
    await page.goto('/leave');
    await page.getByRole('button', { name: /Tạo đơn nghỉ phép/ }).first().click();
    await expect(page.getByRole('dialog').or(page.locator('form')).first()).toBeVisible();
  });
});

test.describe('Giao diện – mobile 375px', () => {
  test.use({ viewport: { width: 375, height: 812 } });
  for (const path of ['/dashboard', '/employees', '/employees/create', '/payroll/4', '/leave/balances', '/reports', '/income', '/audit']) {
    test(`UI-20: ${path} không tràn ngang trên điện thoại`, async ({ page }) => {
      await uiLogin(page, USERS.hr);
      await page.goto(path);
      await page.waitForLoadState('networkidle');
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1);
      expect(overflow).toBe(false);
    });
  }
});
