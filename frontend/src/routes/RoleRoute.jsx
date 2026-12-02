import React from 'react';
import { Link, Outlet } from 'react-router-dom';
import { ShieldAlert } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';

/** Trang báo không có quyền (thay cho việc âm thầm chuyển về Tổng quan). */
export function ForbiddenPage({ reason }) {
  return (
    <div className="flex min-h-[60vh] items-center justify-center px-4">
      <div className="max-w-md rounded-2xl border border-slate-200 bg-white p-8 text-center shadow-sm">
        <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-amber-50 text-amber-600">
          <ShieldAlert className="h-7 w-7" />
        </div>
        <h2 className="text-lg font-bold text-slate-900">Bạn không có quyền truy cập trang này</h2>
        <p className="mt-2 text-sm text-slate-600">
          {reason || 'Chức năng này dành cho vai trò hoặc quyền khác. Nếu cần sử dụng, hãy liên hệ HR hoặc quản trị hệ thống.'}
        </p>
        <Link
          to="/dashboard"
          className="mt-6 inline-flex items-center rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700"
        >
          Về trang Tổng quan
        </Link>
      </div>
    </div>
  );
}

/**
 * Giới hạn route theo role nền tảng HOẶC grant payroll (anyGrant).
 * `requireEmployee`: route cần hồ sơ nhân viên (Admin kỹ thuật không có hồ sơ nên backend trả 403).
 * Đây chỉ là lớp UX; backend vẫn kiểm tra quyền ở mọi API.
 */
export function RoleRoute({ allowedRoles = [], anyGrant = false, requireEmployee = false, children }) {
  const { role, user, hasAnyGrant } = useAuth();

  const restricted = allowedRoles.length > 0 || anyGrant;
  const allowed = !restricted || allowedRoles.includes(role) || (anyGrant && hasAnyGrant);
  const employeeOk = !requireEmployee || Boolean(user?.employeeId);

  if (!allowed) {
    return <ForbiddenPage />;
  }
  if (!employeeOk) {
    return <ForbiddenPage reason="Chức năng này cần tài khoản gắn hồ sơ nhân viên; tài khoản quản trị kỹ thuật không sử dụng được." />;
  }

  return children ? children : <Outlet />;
}

export default RoleRoute;
