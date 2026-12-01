import { APIRequestContext, expect } from '@playwright/test';

export const PASSWORD = 'password123';
export const USERS = {
  admin: 'admin@hnqmedia.example',
  hr: 'nv004@hnqmedia.example', // HR Lead: grant VIEW, PREPARE
  director: 'nv001@hnqmedia.example', // grant APPROVE
  finance: 'nv003@hnqmedia.example', // grant VIEW, LOCK
  ops: 'nv002@hnqmedia.example', // Operations Manager (người dự phòng)
  lead: 'nv008@hnqmedia.example', // Content Lead, duyệt cho team NV009–NV057
  emp: 'nv009@hnqmedia.example',
  kiosk: 'kiosk.letan@hnqmedia.example',
} as const;

export const API = '/api/v1';
const tokens: Record<string, string> = {};

export async function login(request: APIRequestContext, email: string, password = PASSWORD): Promise<string> {
  if (tokens[email]) return tokens[email];
  const res = await request.post(`${API}/auth/login`, { data: { email, password } });
  expect(res.status(), `đăng nhập ${email}`).toBe(200);
  tokens[email] = (await res.json()).token;
  return tokens[email];
}

export function forget(email: string) {
  delete tokens[email];
}

export type Resp = { status: number; body: any; headers: Record<string, string> };

/** Gọi API với token (hoặc không token) và trả {status, body}. */
export async function call(
  request: APIRequestContext,
  method: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE',
  path: string,
  token?: string | null,
  data?: unknown,
): Promise<Resp> {
  const res = await request.fetch(`${API}${path}`, {
    method,
    headers: token ? { Authorization: `Bearer ${token}` } : {},
    data: data === undefined ? undefined : data,
    failOnStatusCode: false,
  });
  let body: any = null;
  const ct = res.headers()['content-type'] || '';
  if (ct.includes('json')) body = await res.json().catch(() => null);
  else body = await res.body().catch(() => null);
  return { status: res.status(), body, headers: res.headers() };
}

export const codeOf = (r: Resp) => (r.body && typeof r.body === 'object' ? r.body.code : undefined);

// ---- Ngày tháng: tính theo giờ Việt Nam để test không phụ thuộc ngày chạy CI ----
/** Hôm nay (YYYY-MM-DD) theo múi giờ Asia/Ho_Chi_Minh, giống Vn.today() ở backend. */
export const vnToday = (): string => new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Ho_Chi_Minh' }).format(new Date());

export const addDays = (iso: string, n: number): string => {
  const d = new Date(`${iso}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
};

/** 0 = Chủ nhật ... 6 = Thứ bảy */
export const dayOfWeek = (iso: string): number => new Date(`${iso}T00:00:00Z`).getUTCDay();

/** Ngày lễ đã nạp trong CSDL mẫu (V26) — tránh chọn ngày này làm "ngày làm việc". */
const HOLIDAYS = new Set([
  '2027-01-01', '2027-02-05', '2027-02-08', '2027-02-09', '2027-02-10', '2027-02-11',
  '2027-04-16', '2027-04-30', '2027-05-03', '2027-09-02', '2027-09-03',
]);

/** Ngày `want` (0 = CN ... 6 = T7) đầu tiên kể từ hôm nay + minAhead ngày. */
export const nextDow = (want: number, minAhead = 7): string => {
  let d = addDays(vnToday(), minAhead);
  while (dayOfWeek(d) !== want) d = addDays(d, 1);
  return d;
};

/** Ngày làm việc (T2–T6, không phải ngày lễ) đầu tiên kể từ hôm nay + minAhead ngày. */
export const nextWorkday = (minAhead = 7): string => {
  let d = addDays(vnToday(), minAhead);
  while (dayOfWeek(d) === 0 || dayOfWeek(d) === 6 || HOLIDAYS.has(d)) d = addDays(d, 1);
  return d;
};

let seq = Date.now() % 1_000_000;
export const uniq = () => `${Date.now() % 100000000}${seq++}`;

export async function asUser(request: APIRequestContext, who: keyof typeof USERS) {
  return login(request, USERS[who]);
}
