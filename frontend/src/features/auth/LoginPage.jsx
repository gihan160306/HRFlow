import React, { useState } from 'react';
import { useNavigate, useLocation, Navigate } from 'react-router-dom';
import { useAuth } from '../../hooks/useAuth';
import { Mail, Lock, LogIn } from 'lucide-react';
import Button from '../../components/common/Button';
import InputField from '../../components/common/InputField';
import ErrorMessage from '../../components/common/ErrorMessage';
import { IDLE_LOGOUT_FLAG, IDLE_TIMEOUT_MINUTES } from '../../hooks/useIdleLogout';

export function LoginPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const { login, isAuthenticated, isInitializing } = useAuth();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  // Bị đăng xuất vì không thao tác (useIdleLogout): báo lý do một lần.
  const [idleNotice] = useState(() => {
    try {
      const flagged = sessionStorage.getItem(IDLE_LOGOUT_FLAG) === '1';
      sessionStorage.removeItem(IDLE_LOGOUT_FLAG);
      return flagged;
    } catch {
      return false;
    }
  });

  if (!isInitializing && isAuthenticated) {
    return <Navigate to="/dashboard" replace />;
  }

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (!email.trim() || !password) {
      setError('Vui lòng nhập đầy đủ email và mật khẩu.');
      return;
    }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim())) {
      setError('Email không đúng định dạng (ví dụ: manv@congty.com).');
      return;
    }
    setIsLoading(true);
    try {
      const u = await login(email.trim(), password);
      const target = u.mustChangePassword ? '/change-password' : u.role === 'KIOSK' ? '/kiosk' : location.state?.from || '/dashboard';
      navigate(target, { replace: true });
    } catch (err) {
      setError(err.message || 'Đăng nhập không thành công');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div>
      <h3 className="text-lg font-bold text-slate-900 text-center mb-5">Đăng nhập vào hệ thống</h3>

      {idleNotice && (
        <div role="status" className="mb-4 rounded-xl border border-amber-200 bg-amber-50 p-3 text-sm text-amber-800">
          Phiên đã kết thúc do không thao tác trong {IDLE_TIMEOUT_MINUTES} phút. Vui lòng đăng nhập lại.
        </div>
      )}
      {error && <ErrorMessage title="Không đăng nhập được" message={error} className="mb-4" />}

      <form onSubmit={handleSubmit} className="space-y-4" noValidate>
        <InputField
          label="Địa chỉ Email"
          type="email"
          icon={Mail}
          placeholder="manv@congty.com"
          autoComplete="username"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />

        <InputField
          label="Mật khẩu"
          type="password"
          icon={Lock}
          placeholder="••••••••"
          autoComplete="current-password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />

        <Button type="submit" variant="primary" className="w-full mt-2" isLoading={isLoading} icon={LogIn}>
          Đăng nhập
        </Button>
      </form>
    </div>
  );
}

export default LoginPage;
