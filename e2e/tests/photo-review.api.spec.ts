import { test, expect } from '@playwright/test';
import { API, PASSWORD, USERS, call, codeOf, login, vnToday, addDays } from './helpers';

// Ảnh JPEG 1x1 (hợp lệ) dùng làm ảnh minh chứng khi giả lập máy chấm công tại quầy.
const JPEG = 'ffd8ffe000104a46494600010100000100010000ffdb004300080606070605080707070909080a0c140d0c0b0b0c1912130f141d1a1f1e1d1a1c1c20242e2720222c231c1c2837292c30313434341f27393d38323c2e333432ffc0000b080001000101011100ffc4001f0000010501010101010100000000000000000102030405060708090a0bffc400b5100002010303020403050504040000017d01020300041105122131410613516107227114328191a1082342b1c11552d1f02433627282090a161718191a25262728292a3435363738393a434445464748494a535455565758595a636465666768696a737475767778797a838485868788898a92939495969798999aa2a3a4a5a6a7a8a9aab2b3b4b5b6b7b8b9bac2c3c4c5c6c7c8c9cad2d3d4d5d6d7d8d9dae1e2e3e4e5e6e7e8e9eaf1f2f3f4f5f6f7f8f9faffda0008010100003f00fbd3ffd9';
const JPEG_B64 = Buffer.from(JPEG, 'hex').toString('base64');

/** Nhân viên mở QR, máy quầy quét và gửi ảnh -> ghi công kèm ảnh. Trả true nếu ghi được. */
async function punch(request: any, kiosk: string, email: string): Promise<boolean> {
  // Không dùng login() vì nhân viên có thể chưa có tài khoản/đã nghỉ: khi đó bỏ qua, thử người khác.
  const lg = await request.post(`${API}/auth/login`, { data: { email, password: PASSWORD }, failOnStatusCode: false });
  if (lg.status() !== 200) return false;
  const emp = (await lg.json()).token as string;
  const q = await call(request, 'GET', '/attendance/my-qr', emp);
  if (q.status !== 200) return false;
  const sc = await call(request, 'POST', '/kiosk/scan', kiosk, { qrPayload: q.body.qrPayload });
  if (sc.status !== 200) return false;
  const p = await call(request, 'POST', '/kiosk/punch', kiosk, { scanId: sc.body.scanId, photoBase64: JPEG_B64, photoMime: 'image/jpeg' });
  return p.status === 200;
}

test.describe.serial('Hậu kiểm ảnh chấm công (HR)', () => {
  const today = vnToday();
  let hr = '';
  let batch: any;

  test.beforeAll(async ({ request }) => {
    hr = await login(request, USERS.hr);
    const kiosk = await login(request, USERS.kiosk);
    // Dữ liệu demo đã có công hôm nay cho gần hết nhân viên: duyệt dần mã nhân viên cho tới khi giả lập được 3 lượt chấm có ảnh.
    // Bỏ qua các tài khoản dùng chung cho ca kiểm thử khác (nv001..nv004, nv008..nv011).
    const skip = new Set([1, 2, 3, 4, 8, 9, 10, 11]);
    let ok = 0;
    for (let n = 5; n <= 100 && ok < 3; n++) {
      if (skip.has(n)) continue;
      if (await punch(request, kiosk, `nv${String(n).padStart(3, '0')}@hnqmedia.example`)) ok++;
    }
    // Cần ít nhất một lượt chấm hôm nay còn ảnh để lấy mẫu
    test.skip(ok === 0, 'Không giả lập được lượt chấm nào hôm nay (nhân viên đã chấm đủ) – chạy lại trên CSDL demo sạch');
  });

  test('PR-01: chỉ HR dùng được chức năng hậu kiểm', async ({ request }) => {
    for (const who of ['lead', 'emp', 'admin', 'kiosk'] as const) {
      const t = await login(request, USERS[who]);
      expect((await call(request, 'GET', '/attendance/photo-reviews', t)).status, who).toBe(403);
      expect((await call(request, 'GET', '/attendance/photo-reviews/report', t)).status, who).toBe(403);
      expect((await call(request, 'POST', '/attendance/photo-reviews', t, { fromDate: today, toDate: today, percent: 5 })).status, who).toBe(403);
    }
    expect((await call(request, 'GET', '/attendance/photo-reviews', hr)).status).toBe(200);
  });

  test('PR-02: kiểm tra dữ liệu đầu vào khi lấy mẫu', async ({ request }) => {
    const post = (b: any) => call(request, 'POST', '/attendance/photo-reviews', hr, b);
    expect((await post({ fromDate: today, toDate: today, percent: 0 })).status).toBe(422);
    expect((await post({ fromDate: today, toDate: today, percent: 101 })).status).toBe(422);
    expect((await post({ fromDate: today, toDate: addDays(today, -1), percent: 5 })).status).toBe(422);
    expect((await post({ fromDate: addDays(today, -200), toDate: today, percent: 5 })).status).toBe(422);
    expect((await post({ fromDate: today, toDate: addDays(today, 3), percent: 5 })).status).toBe(422);
    const none = await post({ fromDate: '2020-01-01', toDate: '2020-01-31', percent: 5 });
    expect(none.status).toBe(422);
    expect(codeOf(none)).toBe('NO_PHOTO_TO_REVIEW');
  });

  test('PR-03: lấy mẫu ngẫu nhiên, mọi lượt ở trạng thái chưa kiểm, không lấy lượt của người tạo', async ({ request }) => {
    const r = await call(request, 'POST', '/attendance/photo-reviews', hr, { fromDate: today, toDate: today, percent: 100, note: 'Kiểm thử Playwright' });
    expect(r.status).toBe(201);
    batch = r.body;
    expect(batch.sampleSize).toBe(batch.populationSize);
    expect(batch.items.length).toBe(batch.sampleSize);
    expect(batch.items.every((i: any) => i.result === 'PENDING' && (i.hasCheckInPhoto || i.hasCheckOutPhoto))).toBe(true);
    expect(batch.items.some((i: any) => i.employeeCode === 'NV004')).toBe(false);
    // Lượt đã vào một đợt thì không bị lấy lại
    const again = await call(request, 'POST', '/attendance/photo-reviews', hr, { fromDate: today, toDate: today, percent: 100 });
    expect(again.status).toBe(422);
    expect(codeOf(again)).toBe('NO_PHOTO_TO_REVIEW');
  });

  test('PR-04: ghi kết quả Đạt / Nghi vấn, bắt buộc ghi chú khi nghi vấn, không sửa lại kết quả', async ({ request }) => {
    const [a, b] = batch.items;
    const url = (item: any) => `/attendance/photo-reviews/${batch.id}/items/${item.id}`;
    // xem ảnh (có nhật ký VIEW_ATTENDANCE_PHOTO)
    const photo = await call(request, 'GET', `/attendance/${a.attendanceId}/photo?kind=${a.hasCheckInPhoto ? 'in' : 'out'}`, hr);
    expect(photo.status).toBe(200);
    expect(photo.headers['content-type']).toContain('image/jpeg');
    // nghi vấn mà không có ghi chú
    const noNote = await call(request, 'POST', `${url(a)}/decision`, hr, { result: 'SUSPICIOUS' });
    expect(noNote.status).toBe(422);
    expect(codeOf(noNote)).toBe('NOTE_REQUIRED');
    expect((await call(request, 'POST', `${url(a)}/decision`, hr, { result: 'KHAC' })).status).toBe(422);
    // người khác HR không ghi được kết quả
    expect((await call(request, 'POST', `${url(a)}/decision`, await login(request, USERS.lead), { result: 'PASSED' })).status).toBe(403);
    const passed = await call(request, 'POST', `${url(a)}/decision`, hr, { result: 'PASSED' });
    expect(passed.status).toBe(200);
    const itemA = passed.body.items.find((i: any) => i.id === a.id);
    expect(itemA.result).toBe('PASSED');
    expect(itemA.reviewedByName).toBeTruthy();
    expect(itemA.reviewedAt).toBeTruthy();
    // đã có kết quả thì không ghi lại
    expect((await call(request, 'POST', `${url(a)}/decision`, hr, { result: 'SUSPICIOUS', note: 'đổi ý' })).status).toBe(409);
    if (b) {
      const sus = await call(request, 'POST', `${url(b)}/decision`, hr, { result: 'SUSPICIOUS', note: 'Người trong ảnh không khớp hồ sơ' });
      expect(sus.status).toBe(200);
      expect(sus.body.openSuspiciousCount).toBe(1);
      // đóng nghi vấn: cần kết luận; chỉ đóng được lượt nghi vấn, đóng một lần
      expect((await call(request, 'POST', `${url(a)}/resolve`, hr, { note: 'x' })).status).toBe(409);
      expect((await call(request, 'POST', `${url(b)}/resolve`, hr, { note: ' ' })).status).toBeGreaterThanOrEqual(400);
      const res = await call(request, 'POST', `${url(b)}/resolve`, hr, { note: 'Đã gặp nhân viên, nhân viên nhờ đồng nghiệp bấm hộ; nhắc nhở' });
      expect(res.status).toBe(200);
      expect(res.body.openSuspiciousCount).toBe(0);
      expect((await call(request, 'POST', `${url(b)}/resolve`, hr, { note: 'lần 2' })).status).toBe(409);
    }
  });

  test('PR-05: kiểm hết các lượt thì đợt hoàn thành; báo cáo tổng hợp đúng', async ({ request }) => {
    for (const it of batch.items) {
      const cur = await call(request, 'GET', `/attendance/photo-reviews/${batch.id}`, hr);
      const now = cur.body.items.find((i: any) => i.id === it.id);
      if (now.result === 'PENDING') {
        expect((await call(request, 'POST', `/attendance/photo-reviews/${batch.id}/items/${it.id}/decision`, hr, { result: 'PASSED' })).status).toBe(200);
      }
    }
    const d = await call(request, 'GET', `/attendance/photo-reviews/${batch.id}`, hr);
    expect(d.body.pendingCount).toBe(0);
    expect(d.body.completedAt).toBeTruthy();

    const rep = await call(request, 'GET', `/attendance/photo-reviews/report?from=${today}&to=${today}`, hr);
    expect(rep.status).toBe(200);
    expect(rep.body.batchCount).toBeGreaterThanOrEqual(1);
    expect(rep.body.sampled).toBeGreaterThanOrEqual(batch.sampleSize);
    expect(rep.body.reviewed).toBe(rep.body.passed + rep.body.suspicious);
    expect(rep.body.pending).toBe(0);
    expect(rep.body.byReviewer.length).toBeGreaterThanOrEqual(1);
    expect(rep.body.batches.some((b: any) => b.id === batch.id)).toBe(true);
    expect((await call(request, 'GET', `/attendance/photo-reviews/report?from=${today}&to=${addDays(today, -1)}`, hr)).status).toBe(422);
  });
});
