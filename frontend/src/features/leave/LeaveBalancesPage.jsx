import React, { useMemo, useState } from 'react';
import { Search, SlidersHorizontal } from 'lucide-react';
import useAsync from '../../hooks/useAsync';
import leaveApi from '../../api/leaveApi';
import Button from '../../components/common/Button';
import DataTable from '../../components/common/DataTable';
import FormModal from '../../components/common/FormModal';

const fmt = (n) => (n === null || n === undefined ? '-' : Number(n).toLocaleString('vi-VN', { maximumFractionDigits: 2 }));

/** HR xem và điều chỉnh quỹ phép năm của toàn công ty (tự tạo quỹ cho nhân viên mới). */
export function LeaveBalancesPage() {
  const thisYear = new Date().getFullYear();
  const [year, setYear] = useState(thisYear);
  const [query, setQuery] = useState('');
  const [editing, setEditing] = useState(null);
  const { data, loading, error, reload } = useAsync(() => leaveApi.balances({ year }), [year]);

  const rows = useMemo(() => {
    const q = query.trim().toLowerCase();
    return (data || []).filter((r) => !q || `${r.employeeCode} ${r.employeeName}`.toLowerCase().includes(q));
  }, [data, query]);

  const columns = [
    { key: 'employee', header: 'Nhân viên', render: (r) => (
      <div><p className="font-semibold text-slate-900">{r.employeeName}</p><p className="text-xs text-slate-500">{r.employeeCode}</p></div>
    ) },
    { key: 'openingDays', header: 'Tồn đầu', align: 'right', render: (r) => fmt(r.openingDays) },
    { key: 'accruedDays', header: 'Phát sinh', align: 'right', render: (r) => fmt(r.accruedDays) },
    { key: 'adjustedDays', header: 'Điều chỉnh', align: 'right', render: (r) => fmt(r.adjustedDays) },
    { key: 'usedDays', header: 'Đã dùng', align: 'right', render: (r) => fmt(r.usedDays) },
    { key: 'pendingDays', header: 'Chờ duyệt', align: 'right', render: (r) => fmt(r.pendingDays) },
    { key: 'remainingDays', header: 'Còn lại', align: 'right', render: (r) => (
      <span className={Number(r.remainingDays) <= 0 ? 'font-bold text-red-600' : 'font-bold text-emerald-700'}>{fmt(r.remainingDays)}</span>
    ) },
    { key: 'actions', header: '', align: 'right', render: (r) => (
      <Button size="sm" variant="outline" icon={SlidersHorizontal} onClick={() => setEditing(r)}>Điều chỉnh</Button>
    ) },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">Quỹ phép nhân viên</h1>
          <p className="text-sm text-slate-500 mt-0.5">
            Phép năm cấp tự động: 12 ngày + 1 ngày mỗi 5 năm thâm niên, nhân viên vào làm trong năm được tính theo tỷ lệ tháng.
          </p>
        </div>
        <div className="flex gap-2">
          <select
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            value={year}
            onChange={(e) => setYear(Number(e.target.value))}
            aria-label="Năm"
          >
            {[thisYear - 1, thisYear, thisYear + 1].map((y) => <option key={y} value={y}>Năm {y}</option>)}
          </select>
          <div className="relative">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
            <input
              className="rounded-lg border border-slate-300 bg-white py-2 pl-9 pr-3 text-sm"
              placeholder="Tìm mã hoặc tên..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
          </div>
        </div>
      </div>

      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm overflow-hidden">
        <DataTable columns={columns} rows={rows} loading={loading} error={error} onRetry={reload} rowKey="employeeId"
          emptyTitle="Không có nhân viên phù hợp" />
      </div>

      <FormModal
        isOpen={Boolean(editing)}
        title={editing ? `Điều chỉnh quỹ phép ${year} – ${editing.employeeName}` : ''}
        description={editing ? `Hiện còn ${fmt(editing.remainingDays)} ngày. Nhập số âm để giảm. Mỗi lần tối đa ±60 ngày, không làm số dư âm.` : ''}
        fields={[
          { name: 'deltaDays', label: 'Số ngày điều chỉnh', type: 'number', step: '0.5', required: true },
          { name: 'reason', label: 'Lý do', required: true, placeholder: 'VD: chuyển phép tồn năm trước theo quyết định...' },
        ]}
        submitLabel="Lưu điều chỉnh"
        onClose={() => setEditing(null)}
        onSubmit={async (v) => {
          const delta = Number(v.deltaDays);
          if (!delta) throw new Error('Số ngày điều chỉnh phải khác 0');
          await leaveApi.adjustBalance({ employeeId: editing.employeeId, year, deltaDays: delta, reason: v.reason.trim() });
          reload();
        }}
      />
    </div>
  );
}

export default LeaveBalancesPage;
