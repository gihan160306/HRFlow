import React, { Suspense, lazy } from 'react';
import Loading from '../components/common/Loading';
import { Routes, Route, Navigate } from 'react-router-dom';
import ProtectedRoute from './ProtectedRoute';
import RoleRoute from './RoleRoute';
import MainLayout from '../layouts/MainLayout';
import AuthLayout from '../layouts/AuthLayout';

import CoverPage from '../features/home/CoverPage';
import LoginPage from '../features/auth/LoginPage';
const ChangePasswordPage = lazy(() => import('../features/auth/ChangePasswordPage'));
import DashboardPage from '../features/dashboard/DashboardPage';
const EmployeeListPage = lazy(() => import('../features/employees/EmployeeListPage'));
const EmployeeDetailPage = lazy(() => import('../features/employees/EmployeeDetailPage'));
const EmployeeFormPage = lazy(() => import('../features/employees/EmployeeFormPage'));
const DepartmentListPage = lazy(() => import('../features/departments/DepartmentListPage'));
const ContractListPage = lazy(() => import('../features/contracts/ContractListPage'));
const AttendancePage = lazy(() => import('../features/attendance/AttendancePage'));
const PhotoReviewPage = lazy(() => import('../features/attendance/PhotoReviewPage'));
const KioskPage = lazy(() => import('../features/kiosk/KioskPage'));
const LeaveRequestPage = lazy(() => import('../features/leave/LeaveRequestPage'));
const LeaveApprovalPage = lazy(() => import('../features/leave/LeaveApprovalPage'));
const LeaveBalancesPage = lazy(() => import('../features/leave/LeaveBalancesPage'));
const OvertimeSchedulePage = lazy(() => import('../features/overtime/OvertimeSchedulePage'));
const OvertimeRegistrationPage = lazy(() => import('../features/overtime/OvertimeRegistrationPage'));
const OvertimeApprovalPage = lazy(() => import('../features/overtime/OvertimeApprovalPage'));
const PayrollListPage = lazy(() => import('../features/payroll/PayrollListPage'));
const PayrollDetailPage = lazy(() => import('../features/payroll/PayrollDetailPage'));
const PayslipPage = lazy(() => import('../features/payslip/PayslipPage'));

const AccountsPage = lazy(() => import('../features/admin/AccountsPage'));
const ApprovalRoutesPage = lazy(() => import('../features/admin/ApprovalRoutesPage'));
const AuditLogPage = lazy(() => import('../features/admin/AuditLogPage'));
const OvertimeActualPage = lazy(() => import('../features/overtime/OvertimeActualPage'));
const IncomePage = lazy(() => import('../features/income/IncomePage'));
const PayrollSettingsPage = lazy(() => import('../features/payroll/PayrollSettingsPage'));
const ReportsPage = lazy(() => import('../features/reports/ReportsPage'));
const NotificationsPage = lazy(() => import('../features/notifications/NotificationsPage'));
const MailboxPage = lazy(() => import('../features/mailbox/MailboxPage'));
const CatalogPage = lazy(() => import('../features/catalog/CatalogPage'));

import { ROLES } from '../utils/constants';

const { ADMIN, HR, MANAGER, EMPLOYEE, KIOSK } = ROLES;

// Lớp UX: ẩn trang không có quyền. Backend vẫn là nơi kiểm quyền thật sự (401/403/404).
const guard = (element, props) => <RoleRoute {...props}>{element}</RoleRoute>;

export function AppRoutes() {
  return (
    <Suspense fallback={<Loading fullPage message="Đang tải trang..." />}>
    <Routes>
      {/* Trang bìa công ty (công khai): đã đăng nhập thì tự vào dashboard */}
      <Route path="/" element={<CoverPage />} />

      <Route element={<AuthLayout />}>
        <Route path="/login" element={<LoginPage />} />
      </Route>

      <Route element={<ProtectedRoute />}>
        {/* Máy chấm công tại quầy: toàn màn hình, không menu (SRS FR-07, DEC-10) */}
        <Route path="/kiosk" element={guard(<KioskPage />, { allowedRoles: [KIOSK] })} />

        <Route element={<MainLayout />}>
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/change-password" element={<ChangePasswordPage />} />

          {/* Nhân sự: HR toàn công ty, Manager team, Admin chỉ định danh tối thiểu */}
          <Route path="/employees" element={guard(<EmployeeListPage />, { allowedRoles: [ADMIN, HR, MANAGER] })} />
          <Route path="/employees/create" element={guard(<EmployeeFormPage />, { allowedRoles: [HR] })} />
          <Route path="/employees/:id/edit" element={guard(<EmployeeFormPage />, { allowedRoles: [HR] })} />
          <Route path="/employees/:id" element={guard(<EmployeeDetailPage />, { allowedRoles: [ADMIN, HR, MANAGER] })} />
          <Route path="/profile" element={guard(<EmployeeDetailPage self />, { requireEmployee: true })} />

          <Route path="/departments" element={guard(<DepartmentListPage />, { allowedRoles: [ADMIN, HR] })} />

          {/* Hợp đồng: HR toàn bộ; nhân viên/quản lý chỉ xem của mình; Admin không truy cập */}
          <Route path="/contracts" element={guard(<ContractListPage />, { allowedRoles: [HR, MANAGER, EMPLOYEE], requireEmployee: true })} />

          <Route path="/attendance" element={guard(<AttendancePage />, { allowedRoles: [HR, MANAGER, EMPLOYEE], requireEmployee: true })} />

          {/* Hậu kiểm ảnh minh chứng chấm công: chỉ HR */}
          <Route path="/attendance/photo-review" element={guard(<PhotoReviewPage />, { allowedRoles: [HR], requireEmployee: true })} />

          <Route path="/leave" element={guard(<LeaveRequestPage />, { allowedRoles: [HR, MANAGER, EMPLOYEE], requireEmployee: true })} />
          <Route path="/leave/balances" element={guard(<LeaveBalancesPage />, { allowedRoles: [HR] })} />
          <Route path="/leave/approval" element={guard(<LeaveApprovalPage />, { allowedRoles: [HR, MANAGER], requireEmployee: true })} />

          <Route path="/overtime" element={guard(<OvertimeSchedulePage />, { allowedRoles: [HR, MANAGER, EMPLOYEE], requireEmployee: true })} />
          <Route path="/overtime/registration" element={guard(<OvertimeRegistrationPage />, { allowedRoles: [HR, MANAGER, EMPLOYEE], requireEmployee: true })} />
          <Route path="/overtime/approval" element={guard(<OvertimeApprovalPage />, { allowedRoles: [HR, MANAGER], requireEmployee: true })} />

          <Route path="/overtime/actual" element={guard(<OvertimeActualPage />, { allowedRoles: [HR, MANAGER, EMPLOYEE], requireEmployee: true })} />

          {/* Quản trị: tài khoản, quyền payroll, tuyến duyệt, nhật ký */}
          <Route path="/accounts" element={guard(<AccountsPage />, { allowedRoles: [ADMIN, HR] })} />
          <Route path="/approval-routes" element={guard(<ApprovalRoutesPage />, { allowedRoles: [ADMIN, HR] })} />
          <Route path="/audit" element={guard(<AuditLogPage />, { allowedRoles: [ADMIN, HR] })} />

          <Route path="/income" element={guard(<IncomePage />, { allowedRoles: [HR, MANAGER, EMPLOYEE], requireEmployee: true })} />
          <Route path="/reports" element={guard(<ReportsPage />, { allowedRoles: [ADMIN, HR, MANAGER] })} />
          <Route path="/notifications" element={<NotificationsPage />} />
          <Route path="/mailbox" element={<MailboxPage />} />
          <Route path="/catalog" element={<CatalogPage />} />

          {/* Payroll: theo grant VIEW/PREPARE/APPROVE/LOCK, không theo role */}
          <Route path="/payroll/settings" element={guard(<PayrollSettingsPage />, { anyGrant: true, allowedRoles: [HR] })} />
          <Route path="/payroll" element={guard(<PayrollListPage />, { anyGrant: true })} />
          <Route path="/payroll/:id" element={guard(<PayrollDetailPage />, { anyGrant: true })} />

          <Route path="/payslip" element={guard(<PayslipPage />, { allowedRoles: [HR, MANAGER, EMPLOYEE], requireEmployee: true })} />

          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Route>
      </Route>
    </Routes>
    </Suspense>
  );
}

export default AppRoutes;
