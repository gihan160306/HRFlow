import { test, expect } from '@playwright/test';
import { USERS, addDays, call, codeOf, login, nextDow, nextWorkday, vnToday } from './helpers';

const lv = (extra: Record<string, unknown> = {}) => ({ leaveTypeId: 1, unit: 'FULL_DAY', startDate: '2026-12-14', endDate: '2026-12-14', reason: 'kiểm thử', ...extra });
const E = (n: number) => `nv0${n}@hnqmedia.example`;

test.describe('Nghỉ phép', () => {
  test('LEA-20..29: xem trước, ngày kết thúc, khoảng quá dài, thiếu minh chứng, loại nghỉ, số dư', async ({ request }) => {
    const t = await login(request, E(48));
    const pv = await call(request, 'POST', '/leave-requests/preview', t, lv({ startDate: '2026-12-12', endDate: '2026-12-13' }));
    expect(codeOf(pv)).toBe('NO_WORKING_TIME');
    expect((await call(request, 'POST', '/leave-requests', t, lv({ endDate: '2026-12-10' }))).status).toBe(422);
    expect((await call(request, 'POST', '/leave-requests', t, lv({ endDate: '2027-06-30' }))).status).toBe(422);
    expect(codeOf(await call(request, 'POST', '/leave-requests?submit=true', t, lv({ leaveTypeId: 4 })))).toBe('EVIDENCE_REQUIRED');
    expect((await call(request, 'POST', '/leave-requests?submit=true', t, lv({ leaveTypeId: 99 }))).status).toBe(422);
    expect(codeOf(await call(request, 'POST', '/leave-requests?submit=true', t, lv({ startDate: '2026-12-03', endDate: '2026-12-31' })))).toBe('INSUFFICIENT_BALANCE');
    expect((await call(request, 'POST', '/leave-requests?submit=true', t, lv({ unit: 'HOURS', startTime: '15:00', endTime: '13:00' }))).status).toBe(422);
    expect((await call(request, 'POST', '/leave-requests?submit=true', t, lv({ unit: 'XYZ' }))).status).toBe(422);
  });

  test('LV-01..13: vòng đời đơn nghỉ — nháp, sửa, gửi, từ chối, hủy, số dư', async ({ request }) => {
    const t = await login(request, E(45));
    const lead = await login(request, USERS.lead);
    const d = await call(request, 'POST', '/leave-requests', t, lv());
    expect(d.body.status).toBe('DRAFT');
    const upd = await call(request, 'PUT', `/leave-requests/${d.body.id}`, t, lv({ startDate: '2026-12-15', endDate: '2026-12-16' }));
    expect(Number(upd.body.durationDays)).toBe(2);
    const sub = await call(request, 'POST', `/leave-requests/${d.body.id}/submit`, t, {});
    expect(sub.body.status).toBe('PENDING');
    expect(sub.body.primaryApproverId).toBe(8);
    expect((await call(request, 'PUT', `/leave-requests/${d.body.id}`, t, lv())).status).toBe(409);
    expect((await call(request, 'POST', `/leave-requests/${d.body.id}/submit`, t, {})).status).toBe(409);
    expect((await call(request, 'POST', `/leave-requests/${d.body.id}/reject`, lead, { reason: '' })).status).toBe(422);
    const rej = await call(request, 'POST', `/leave-requests/${d.body.id}/reject`, lead, { reason: 'Trùng deadline' });
    expect(rej.body.status).toBe('REJECTED');
    expect((await call(request, 'POST', `/leave-requests/${d.body.id}/approve`, lead, { reason: 'x' })).status).toBe(409);
    const pend = await call(request, 'POST', '/leave-requests?submit=true', t, lv({ startDate: '2026-12-23', endDate: '2026-12-24' }));
    expect(Number((await call(request, 'GET', '/leave-balances/me?year=2026', t)).body.pendingDays)).toBe(2);
    await call(request, 'POST', `/leave-requests/${pend.body.id}/cancel`, t, {});
    expect(Number((await call(request, 'GET', '/leave-balances/me?year=2026', t)).body.pendingDays)).toBe(0);
  });

  test('LEA-30..39: tự duyệt bị chặn; không thuộc tuyến duyệt bị chặn; duyệt trừ phép; hủy hoàn phép', async ({ request }) => {
    const t = await login(request, E(46));
    const lead = await login(request, USERS.lead);
    const l = await call(request, 'POST', '/leave-requests?submit=true', t, lv({ startDate: '2026-12-17', endDate: '2026-12-17' }));
    expect(codeOf(await call(request, 'POST', `/leave-requests/${l.body.id}/approve`, t, {}))).toBe('SELF_APPROVAL_FORBIDDEN');
    expect((await call(request, 'POST', `/leave-requests/${l.body.id}/approve`, await login(request, USERS.hr), {})).status).toBe(403);
    expect(codeOf(await call(request, 'POST', `/leave-requests/${l.body.id}/approve`, await login(request, USERS.ops), { backupReason: 'x' }))).toBe('PRIMARY_APPROVER_AVAILABLE');
    const before = Number((await call(request, 'GET', '/leave-balances/me?year=2026', t)).body.usedDays);
    const ap = await call(request, 'POST', `/leave-requests/${l.body.id}/approve`, lead, { reason: 'ok' });
    expect(ap.body.status).toBe('APPROVED');
    expect(Number((await call(request, 'GET', '/leave-balances/me?year=2026', t)).body.usedDays) - before).toBe(1);
    expect((await call(request, 'POST', `/leave-requests/${l.body.id}/cancel`, t, {})).status).toBe(409);
    const cr = await call(request, 'POST', `/leave-requests/${l.body.id}/cancel-request`, t, { reason: 'Đổi kế hoạch' });
    expect(cr.body.kind).toBe('CANCEL_REQUEST');
    await call(request, 'POST', `/leave-requests/${cr.body.id}/approve`, lead, { reason: 'ok' });
    expect(Number((await call(request, 'GET', '/leave-balances/me?year=2026', t)).body.usedDays)).toBe(before);
  });

  test('LV-14..22: nửa ngày, theo giờ, chồng ca/giờ', async ({ request }) => {
    const t = await login(request, E(47));
    const am = await call(request, 'POST', '/leave-requests?submit=true', t, lv({ unit: 'HALF_DAY_AM', startDate: '2026-12-28', endDate: '2026-12-28' }));
    expect(Math.abs(Number(am.body.durationDays) - 0.4375)).toBeLessThan(1e-4);
    expect((await call(request, 'POST', '/leave-requests?submit=true', t, lv({ unit: 'HALF_DAY_PM', startDate: '2026-12-28', endDate: '2026-12-28' }))).status).toBe(201);
    expect(codeOf(await call(request, 'POST', '/leave-requests?submit=true', t, lv({ unit: 'HOURS', startDate: '2026-12-28', endDate: '2026-12-28', startTime: '09:00', endTime: '10:00' })))).toBe('LEAVE_OVERLAP');
    const h1 = await call(request, 'POST', '/leave-requests?submit=true', t, lv({ unit: 'HOURS', startDate: '2026-12-29', endDate: '2026-12-29', startTime: '14:00', endTime: '16:00' }));
    expect(h1.body.durationMinutes).toBe(120);
    expect(codeOf(await call(request, 'POST', '/leave-requests?submit=true', t, lv({ unit: 'HOURS', startDate: '2026-12-29', endDate: '2026-12-29', startTime: '15:00', endTime: '17:00' })))).toBe('LEAVE_OVERLAP');
    expect((await call(request, 'POST', '/leave-requests?submit=true', t, lv({ unit: 'HOURS', startDate: '2026-12-29', endDate: '2026-12-29', startTime: '16:00', endTime: '17:00' }))).status).toBe(201);
    expect((await call(request, 'POST', '/leave-requests?submit=true', t, lv({ unit: 'HALF_DAY_AM', startDate: '2026-12-30', endDate: '2026-12-31' }))).status).toBe(422);
  });

  test('LV-23: đơn qua năm bỏ cuối tuần và ngày lễ 01/01/2027', async ({ request }) => {
    const t = await login(request, E(48));
    const pv = await call(request, 'POST', '/leave-requests/preview', t, lv({ startDate: '2026-12-30', endDate: '2027-01-05' }));
    expect(Number(pv.body.totalDays)).toBe(4);
    expect(pv.body.days.map((d: any) => d.date)).not.toContain('2027-01-01');
  });

  test('LEA-44/47: không xin nghỉ cho ngày đã đi làm; HR điều chỉnh phép không âm, tối đa 60 ngày', async ({ request }) => {
    const t = await login(request, E(49));
    const hr = await login(request, USERS.hr);
    const past = await call(request, 'POST', '/leave-requests?submit=true', t, lv({ startDate: '2026-11-10', endDate: '2026-11-10' }));
    expect(codeOf(past)).toBe('ALREADY_WORKED');
    expect((await call(request, 'POST', '/leave-balances/adjust', hr, { employeeId: 49, year: 2026, deltaDays: -100, reason: 'x' })).status).toBe(422);
    expect(codeOf(await call(request, 'POST', '/leave-balances/adjust', hr, { employeeId: 49, year: 2026, deltaDays: -59, reason: 'x' }))).toBe('NEGATIVE_BALANCE');
    expect((await call(request, 'POST', '/leave-balances/adjust', hr, { employeeId: 49, year: 2026, deltaDays: 0, reason: 'x' })).status).toBe(422);
    expect((await call(request, 'POST', '/leave-balances/adjust', hr, { employeeId: 99999, year: 2026, deltaDays: 1, reason: 'x' })).status).toBe(404);
    expect((await call(request, 'POST', '/leave-balances/adjust', hr, { employeeId: 49, year: 2026, deltaDays: 1, reason: 'Thưởng' })).status).toBe(200);
  });

  test('CON-01/03: duyệt đồng thời — đúng một thành công; gửi đồng thời hai đơn trùng ngày — chỉ một đơn PENDING', async ({ request }) => {
    const lead = await login(request, USERS.lead);
    const t = await login(request, E(51));
    const l = await call(request, 'POST', '/leave-requests?submit=true', t, lv({ leaveTypeId: 3, startDate: '2026-12-21', endDate: '2026-12-21' }));
    const r = await Promise.all([1, 2].map(() => call(request, 'POST', `/leave-requests/${l.body.id}/approve`, lead, { reason: 'ok' })));
    expect(r.map((x) => x.status).sort()).toEqual([200, 409]);
    const t2 = await login(request, E(55));
    const ids: number[] = [];
    for (let i = 0; i < 2; i++) ids.push((await call(request, 'POST', '/leave-requests', t2, lv({ leaveTypeId: 3, startDate: '2026-12-22', endDate: '2026-12-22' }))).body.id);
    const s = await Promise.all(ids.map((id) => call(request, 'POST', `/leave-requests/${id}/submit`, t2, {})));
    expect(s.filter((x) => x.status === 200 || x.status === 201).length).toBe(1);
  });
});

test.describe('Tăng ca (OT)', () => {
  const SAT1 = nextDow(6, 7); // thứ Bảy tới
  const SUN1 = nextDow(0, 7); // Chủ nhật tới
  const SAT2 = nextDow(6, 14); // thứ Bảy kế sau
  const MON1 = nextWorkday(7); // ngày làm việc tới
  const sch = (extra: Record<string, unknown> = {}) => ({ title: 'OT Playwright', workDate: SAT1, startTime: '18:00', endTime: '21:00', description: 'x', departmentId: 3, targetEmployeeIds: [56], ...extra });

  test('OT-20..27: lập lịch OT — ngày quá khứ, giờ sai, chưa chọn NV, ngoài team, vượt 4h/ngày, trùng giờ làm, sai vai trò', async ({ request }) => {
    const lead = await login(request, USERS.lead);
    expect((await call(request, 'POST', '/ot-schedules', lead, sch({ workDate: '2026-11-01' }))).status).toBe(422);
    expect((await call(request, 'POST', '/ot-schedules', lead, sch({ endTime: '07:00' }))).status).toBe(422);
    expect((await call(request, 'POST', '/ot-schedules', lead, sch({ targetEmployeeIds: [] }))).status).toBe(422);
    expect((await call(request, 'POST', '/ot-schedules', lead, sch({ targetEmployeeIds: [20] }))).status).toBe(403);
    expect(codeOf(await call(request, 'POST', '/ot-schedules', lead, sch({ startTime: '06:00', endTime: '12:00', workDate: SUN1 })))).toBe('OT_LIMIT_DAY');
    expect(codeOf(await call(request, 'POST', '/ot-schedules', lead, sch({ workDate: MON1, startTime: '09:00', endTime: '11:00' })))).toBe('OT_OVERLAPS_SCHEDULE');
    expect((await call(request, 'POST', '/ot-schedules', await login(request, USERS.emp), sch())).status).toBe(403);
    expect((await call(request, 'POST', '/ot-schedules', await login(request, USERS.admin), sch())).status).toBe(403);
  });

  test('OT-28..60: luồng đầy đủ — công bố, đăng ký, trùng, duyệt giảm giờ, tự duyệt, chồng giờ, hủy lịch, thông báo', async ({ request }) => {
    const lead = await login(request, USERS.lead);
    const t = await login(request, E(56));
    const o = await call(request, 'POST', '/ot-schedules', lead, sch({ workDate: SAT2 }));
    expect(o.status).toBe(201);
    expect(o.body.dayType).toBe('WEEKLY_OFF');
    expect((await call(request, 'POST', '/ot-registrations', t, { scheduleId: o.body.id, consent: true })).status).toBe(409);
    await call(request, 'POST', `/ot-schedules/${o.body.id}/publish`, lead, {});
    expect((await call(request, 'POST', `/ot-schedules/${o.body.id}/publish`, lead, {})).status).toBe(409);
    expect(codeOf(await call(request, 'POST', '/ot-registrations', t, { scheduleId: o.body.id, consent: false }))).toBe('CONSENT_REQUIRED');
    expect((await call(request, 'POST', '/ot-registrations', await login(request, E(20)), { scheduleId: o.body.id, consent: true })).status).toBe(404);
    expect((await call(request, 'POST', '/ot-registrations', t, { scheduleId: o.body.id, consent: true, startTime: '17:00', endTime: '21:00' })).status).toBe(422);
    const reg = await call(request, 'POST', '/ot-registrations', t, { scheduleId: o.body.id, consent: true, startTime: '18:00', endTime: '20:00' });
    expect(reg.body.registeredMinutes).toBe(120);
    expect((await call(request, 'POST', '/ot-registrations', t, { scheduleId: o.body.id, consent: true })).status).toBe(409);
    // lịch OT thứ hai chồng giờ với đăng ký đã có -> OT_OVERLAP
    expect(codeOf(await call(request, 'POST', '/ot-schedules', lead, sch({ workDate: SAT2, startTime: '19:00', endTime: '20:00' })))).toBe('OT_OVERLAP');
    expect((await call(request, 'POST', `/ot-registrations/${reg.body.id}/approve`, lead, { approvedMinutes: 999 })).status).toBe(422);
    expect((await call(request, 'POST', `/ot-registrations/${reg.body.id}/approve`, t, {})).status).toBe(403);
    const ap = await call(request, 'POST', `/ot-registrations/${reg.body.id}/approve`, lead, { approvedMinutes: 60, reason: 'Chỉ cần 1 giờ' });
    expect(ap.body.approvedMinutes).toBe(60);
    expect((await call(request, 'POST', `/ot-registrations/${reg.body.id}/approve`, lead, {})).status).toBe(409);
    expect((await call(request, 'POST', `/ot-registrations/${reg.body.id}/actual`, lead, { status: 'CONFIRMED', actualStart: `${SAT2}T11:00:00Z`, actualEnd: `${SAT2}T12:00:00Z` })).status).toBe(422);
    const cancel = await call(request, 'POST', `/ot-schedules/${o.body.id}/cancel`, lead, {});
    expect(cancel.body.status).toBe('CANCELLED');
    const mine = await call(request, 'GET', '/ot-registrations/me', t);
    expect(mine.body.find((x: any) => x.id === reg.body.id).status).toBe('CANCELLED');
    const notes = await call(request, 'GET', '/notifications?size=10', t);
    expect(notes.body.content.some((n: any) => /hủy/i.test(n.title))).toBe(true);
  });

  test('OT-41..47: OT ngoài lịch — trùng khoảng, trong giờ hành chính, tương lai, tách qua nửa đêm, tự xác minh', async ({ request }) => {
    const t = await login(request, E(57));
    const lead = await login(request, USERS.lead);
    const a = await call(request, 'POST', '/ot-unscheduled', t, { startAt: '2026-11-27T12:00:00Z', endAt: '2026-11-27T14:00:00Z', description: 'Hỗ trợ khách', evidence: 'Ticket #1' });
    expect(a.status).toBe(201);
    expect(a.body.minutes).toBe(120);
    expect(codeOf(await call(request, 'POST', '/ot-unscheduled', t, { startAt: '2026-11-27T12:00:00Z', endAt: '2026-11-27T14:00:00Z', description: 'Trùng', evidence: 'x' }))).toBe('OT_OVERLAP');
    expect(codeOf(await call(request, 'POST', '/ot-unscheduled', t, { startAt: '2026-11-26T02:00:00Z', endAt: '2026-11-26T04:00:00Z', description: 'Trong giờ làm', evidence: 'x' }))).toBe('OT_OVERLAPS_SCHEDULE');
    expect((await call(request, 'POST', '/ot-unscheduled', t, { startAt: `${addDays(vnToday(), 3)}T12:00:00Z`, endAt: `${addDays(vnToday(), 3)}T14:00:00Z`, description: 'x', evidence: 'x' })).status).toBe(422);
    const mid = await call(request, 'POST', '/ot-unscheduled', t, { startAt: '2026-11-23T16:00:00Z', endAt: '2026-11-23T18:00:00Z', description: 'Qua nửa đêm', evidence: 'x' });
    expect(mid.body.createdSegmentIds.length).toBe(2);
    expect((await call(request, 'POST', `/ot-unscheduled/${a.body.id}/confirm`, t, {})).status).toBe(403);
    expect((await call(request, 'POST', `/ot-unscheduled/${a.body.id}/reject`, lead, {})).status).toBe(422);
    expect((await call(request, 'POST', `/ot-unscheduled/${a.body.id}/confirm`, lead, { note: 'OK' })).body.status).toBe('CONFIRMED');
    expect((await call(request, 'POST', '/ot-unscheduled', t, { startAt: '2026-11-22T12:30:30Z', endAt: '2026-11-22T13:30:00Z', description: 'x', evidence: 'x' })).status).toBe(422);
  });
});
