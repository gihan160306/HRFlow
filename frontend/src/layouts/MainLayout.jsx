import React, { Suspense, useCallback, useState } from 'react';
import Loading from '../components/common/Loading';
import { Outlet } from 'react-router-dom';
import Header from './Header';
import Sidebar from './Sidebar';
import { useAuth } from '../hooks/useAuth';
import useIdleLogout, { IDLE_LOGOUT_FLAG, IDLE_TIMEOUT_MINUTES } from '../hooks/useIdleLogout';

export function MainLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const { logout, isAuthenticated } = useAuth();

  // Tự đăng xuất sau IDLE_TIMEOUT_MINUTES phút không thao tác. Máy chấm công KIOSK dùng màn hình /kiosk
  // (không qua layout này) nên không bị áp dụng.
  const handleTimeout = useCallback(() => {
    try {
      sessionStorage.setItem(IDLE_LOGOUT_FLAG, '1');
    } catch {
      // bỏ qua: chỉ mất thông báo lý do ở trang đăng nhập
    }
    logout();
  }, [logout]);
  const { remainingMs, keepAlive } = useIdleLogout({ enabled: isAuthenticated, onTimeout: handleTimeout });

  return (
    <div className="flex h-screen bg-slate-50 text-slate-900 font-sans overflow-hidden">
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      <div className="flex flex-1 flex-col overflow-hidden">
        <Header onMenuClick={() => setSidebarOpen(true)} />

        <main className="flex-1 overflow-y-auto p-4 sm:p-6 lg:p-8">
          <div className="max-w-7xl mx-auto">
            <Suspense fallback={<Loading message="Đang tải trang..." />}>
              <Outlet />
            </Suspense>
          </div>
        </main>
      </div>

      {remainingMs !== null && (
        <div role="alert" className="fixed bottom-4 right-4 z-[60] max-w-sm rounded-xl border border-amber-300 bg-amber-50 p-4 shadow-lg text-sm text-amber-900">
          <p className="font-bold">Phiên làm việc sắp hết</p>
          <p className="mt-1">
            Không có thao tác trong {IDLE_TIMEOUT_MINUTES} phút. Hệ thống sẽ tự đăng xuất sau {Math.max(1, Math.ceil(remainingMs / 1000))} giây.
          </p>
          <button type="button" onClick={keepAlive} className="mt-2 rounded-lg bg-amber-600 px-3 py-1.5 font-semibold text-white hover:bg-amber-700">
            Tiếp tục làm việc
          </button>
        </div>
      )}
    </div>
  );
}

export default MainLayout;
