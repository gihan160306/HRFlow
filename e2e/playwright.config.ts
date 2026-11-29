import { defineConfig, devices } from '@playwright/test';

/**
 * Kiểm thử tích hợp HRFlow.
 *  - Dự án "api": gọi trực tiếp API qua nginx (mặc định http://localhost:3000/api/v1), không cần trình duyệt.
 *  - Dự án "ui": chạy trình duyệt Chromium (desktop và mobile).
 * Biến môi trường: BASE_URL (mặc định http://localhost:3000), MAILPIT_URL (mặc định http://localhost:8025).
 * Các ca dùng chung một CSDL nên chạy tuần tự (workers = 1); chạy trên CSDL demo sạch (docker compose up).
 */
export default defineConfig({
  testDir: './tests',
  timeout: 60_000,
  expect: { timeout: 10_000 },
  fullyParallel: false,
  workers: 1,
  retries: process.env.CI ? 1 : 0,
  reporter: [['list'], ['html', { open: 'never' }], ['junit', { outputFile: 'test-results/junit.xml' }]],
  use: {
    baseURL: process.env.BASE_URL || 'http://localhost:3000',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  },
  projects: [
    { name: 'api', testMatch: /.*\.api\.spec\.ts/ },
    { name: 'ui', testMatch: /.*\.ui\.spec\.ts/, use: { ...devices['Desktop Chrome'] } },
  ],
});
