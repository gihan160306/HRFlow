import { useEffect, useRef, useState } from 'react';

/** Khóa localStorage lưu thời điểm thao tác gần nhất (dùng chung giữa các tab cùng trình duyệt). */
const ACTIVITY_KEY = 'hrflow_last_activity';
/** Cờ báo cho trang đăng nhập hiển thị lý do bị đăng xuất. */
export const IDLE_LOGOUT_FLAG = 'hrflow_idle_logout';

const EVENTS = ['mousedown', 'mousemove', 'keydown', 'wheel', 'scroll', 'touchstart', 'click'];

/** Số phút không thao tác thì tự đăng xuất (SRS NFR-01); cấu hình bằng VITE_IDLE_TIMEOUT_MINUTES, 0 = tắt. */
export const IDLE_TIMEOUT_MINUTES = (() => {
  const v = Number(import.meta.env?.VITE_IDLE_TIMEOUT_MINUTES);
  return Number.isFinite(v) && v >= 0 && import.meta.env?.VITE_IDLE_TIMEOUT_MINUTES !== undefined ? v : 15;
})();

function readStored() {
  try {
    return Number(localStorage.getItem(ACTIVITY_KEY)) || 0;
  } catch {
    return 0;
  }
}

function writeStored(ts) {
  try {
    localStorage.setItem(ACTIVITY_KEY, String(ts));
  } catch {
    // trình duyệt chặn lưu trữ: vẫn dùng bộ nhớ của tab hiện tại
  }
}

/**
 * Tự đăng xuất khi không có thao tác chuột, bàn phím, cuộn hoặc chạm trong `timeoutMinutes` phút.
 * Trả về số mili giây còn lại khi sắp hết (dưới `warnSeconds`), ngược lại là null; gọi `keepAlive()` để gia hạn.
 * Đây là lớp tiện lợi ở trình duyệt: khi hết hạn gọi onTimeout (đăng xuất, thu hồi token ở máy chủ);
 * token vẫn có hạn tuyệt đối ở backend (APP_JWT_EXPIRATION_MS).
 */
export default function useIdleLogout({ enabled, timeoutMinutes = IDLE_TIMEOUT_MINUTES, warnSeconds = 60, onTimeout }) {
  const [remainingMs, setRemainingMs] = useState(null);
  const lastRef = useRef(Date.now());
  const firedRef = useRef(false);
  const onTimeoutRef = useRef(onTimeout);
  onTimeoutRef.current = onTimeout;

  const active = enabled && timeoutMinutes > 0;

  useEffect(() => {
    if (!active) return undefined;
    const timeoutMs = timeoutMinutes * 60 * 1000;
    const warnMs = warnSeconds * 1000;
    firedRef.current = false;
    lastRef.current = Date.now();
    writeStored(lastRef.current);

    const mark = () => {
      const now = Date.now();
      if (now - lastRef.current < 1000) return; // giảm tải: tối đa 1 lần/giây
      lastRef.current = now;
      writeStored(now);
    };

    const check = () => {
      if (firedRef.current) return;
      const last = Math.max(lastRef.current, readStored());
      const idle = Date.now() - last;
      if (idle >= timeoutMs) {
        firedRef.current = true;
        setRemainingMs(null);
        onTimeoutRef.current?.();
      } else {
        setRemainingMs(timeoutMs - idle <= warnMs ? timeoutMs - idle : null);
      }
    };

    EVENTS.forEach((e) => window.addEventListener(e, mark, { passive: true }));
    const onVisible = () => document.visibilityState === 'visible' && check();
    document.addEventListener('visibilitychange', onVisible);
    const timer = setInterval(check, 1000);
    return () => {
      EVENTS.forEach((e) => window.removeEventListener(e, mark));
      document.removeEventListener('visibilitychange', onVisible);
      clearInterval(timer);
    };
  }, [active, timeoutMinutes, warnSeconds]);

  const keepAlive = () => {
    lastRef.current = Date.now();
    writeStored(lastRef.current);
    setRemainingMs(null);
  };

  return { remainingMs, keepAlive };
}
