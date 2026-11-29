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

let seq = Date.now() % 1_000_000;
export const uniq = () => `${Date.now() % 100000000}${seq++}`;

export async function asUser(request: APIRequestContext, who: keyof typeof USERS) {
  return login(request, USERS[who]);
}
