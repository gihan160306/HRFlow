import React, { useState } from 'react';
import { ClipboardCheck, Eye, CheckCircle2, AlertTriangle, Plus, ShieldCheck, ArrowLeft } from 'lucide-react';
import useAsync from '../../hooks/useAsync';
import attendanceApi from '../../api/attendanceApi';
import Button from '../../components/common/Button';
import Tabs from '../../components/common/Tabs';
import DataTable from '../../components/common/DataTable';
import FormModal from '../../components/common/FormModal';
import PromptDialog from '../../components/common/PromptDialog';
import InputField from '../../components/common/InputField';
import ErrorMessage from '../../components/common/ErrorMessage';
import StatCard from '../../components/dashboard/StatCard';
import { PhotoModal } from './AttendanceHistory';
import { formatDate, formatDateTime, formatTime, todayIso } from '../../utils/formatDate';

const box = 'bg-white rounded-2xl border border-slate-200/80 shadow-sm overflow-hidden';
const RESULT = {
  PENDING: { label: 'Chưa kiểm', cls: 'bg-amber-50 text-amber-700 border-amber-200' },
  PASSED: { label: 'Đạt', cls: 'bg-emerald-50 text-emerald-700 border-emerald-200' },
  SUSPICIOUS: { label: 'Nghi vấn', cls: 'bg-red-50 text-red-700 border-red-200' },
};

function Pill({ value }) {
  const c = RESULT[value] || RESULT.PENDING;
  return <span className={`inline-flex px-2.5 py-0.5 rounded-full text-xs font-semibold border ${c.cls}`}>{c.label}</span>;
}

const addDays = (iso, n) => {
  const d = new Date(`${iso}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
};

/** Chuyển một lượt hậu kiểm thành đối tượng PhotoModal (dùng lại hộp xem ảnh có ghi nhật ký). */
const toPhotoTarget = (it) => ({
  id: it.attendanceId,
  workDate: it.workDate,
  employeeName: it.employeeName,
  hasCheckInPhoto: it.hasCheckInPhoto,
  hasCheckOutPhoto: it.hasCheckOutPhoto,
  checkInAt: it.checkInAt,
  checkOutAt: it.checkOutAt,
  checkInPoint: it.checkInPoint,
  checkOutPoint: it.checkOutPoint,
});

export function PhotoReviewPage() {
  const [tab, setTab] = useState('batches');
  const [selected, setSelected] = useState(null);
  const [createOpen, setCreateOpen] = useState(false);
  const [photoOf, setPhotoOf] = useState(null);
  const [prompt, setPrompt] = useState(null);
  const [actionError, setActionError] = useState('');
  const today = todayIso();
  const [rFrom, setRFrom] = useState(addDays(today, -89));
  const [rTo, setRTo] = useState(today);

  const batches = useAsync(() => attendanceApi.photoReviews(), []);
  const detail = useAsync(() => attendanceApi.photoReview(selected), [selected], { enabled: selected !== null });
  const report = useAsync(() => attendanceApi.photoReviewReport({ from: rFrom, to: rTo }), [rFrom, rTo], { enabled: tab === 'report' });

  const reloadAll = () => {
    batches.reload();
    if (selected !== null) detail.reload();
    if (tab === 'report') report.reload();
  };

  const batchColumns = [
    { key: 'id', header: 'Đợt', render: (b) => `#${b.id}` },
    { key: 'range', header: 'Khoảng ngày', render: (b) => `${formatDate(b.fromDate)} – ${formatDate(b.toDate)}` },
    { key: 'sample', header: 'Mẫu', render: (b) => `${b.sampleSize} / ${b.populationSize} lượt (${b.samplePercent}%)` },
    { key: 'progress', header: 'Kết quả', render: (b) => (
      <span className="text-xs">Đạt {b.passedCount} • Nghi vấn {b.suspiciousCount}{b.openSuspiciousCount > 0 ? ` (${b.openSuspiciousCount} chưa xử lý)` : ''} • Chờ {b.pendingCount}</span>
    ) },
    { key: 'createdByName', header: 'Người tạo' },
    { key: 'createdAt', header: 'Ngày tạo', render: (b) => formatDateTime(b.createdAt) },
    { key: 'actions', header: '', align: 'right', render: (b) => (
      <Button size="sm" variant="outline" icon={Eye} onClick={() => setSelected(b.id)}>{b.completedAt ? 'Xem' : 'Kiểm tra'}</Button>
    ) },
  ];

  const askNote = (title, label, confirmLabel, run, variant = 'primary') => setPrompt({ title, label, confirmLabel, run, variant });

  const itemColumns = [
    { key: 'employee', header: 'Nhân viên', render: (it) => (<><p className="font-semibold text-slate-900">{it.employeeName}</p><p className="text-xs text-slate-500">{it.employeeCode}</p></>) },
    { key: 'workDate', header: 'Ngày', render: (it) => formatDate(it.workDate) },
    { key: 'time', header: 'Vào / ra', render: (it) => <span className="font-mono text-xs">{formatTime(it.checkInAt)} – {formatTime(it.checkOutAt)}</span> },
    { key: 'photo', header: 'Ảnh', render: (it) => (
      it.hasCheckInPhoto || it.hasCheckOutPhoto
        ? <Button size="sm" variant="outline" icon={Eye} onClick={() => setPhotoOf(toPhotoTarget(it))}>Xem ảnh</Button>
        : <span className="text-xs text-slate-400">Đã hết hạn lưu</span>
    ) },
    { key: 'result', header: 'Kết quả', render: (it) => (
      <>
        <Pill value={it.result} />
        {it.note && <p className="text-xs text-slate-500 mt-1">{it.note}</p>}
        {it.reviewedByName && <p className="text-xs text-slate-400 mt-0.5">{it.reviewedByName} • {formatDateTime(it.reviewedAt)}</p>}
        {it.resolvedAt && <p className="text-xs text-emerald-700 mt-0.5">Đã xử lý: {it.resolutionNote} ({it.resolvedByName})</p>}
      </>
    ) },
    { key: 'actions', header: 'Thao tác', align: 'right', render: (it) => (
      <div className="flex justify-end gap-1.5 flex-wrap">
        {it.result === 'PENDING' && (
          <>
            <Button size="sm" icon={CheckCircle2} onClick={() => attendanceApi.decidePhotoReviewItem(selected, it.id, 'PASSED').then(() => { setActionError(''); reloadAll(); }).catch((e) => setActionError(e.message))}>Đạt</Button>
            <Button size="sm" variant="danger" icon={AlertTriangle} onClick={() => askNote(`Nghi vấn: ${it.employeeName} ngày ${formatDate(it.workDate)}`, 'Ghi chú nghi vấn', 'Đánh dấu nghi vấn',
              (note) => attendanceApi.decidePhotoReviewItem(selected, it.id, 'SUSPICIOUS', note).then(reloadAll), 'danger')}>Nghi vấn</Button>
          </>
        )}
        {it.result === 'SUSPICIOUS' && !it.resolvedAt && (
          <Button size="sm" variant="outline" icon={ShieldCheck} onClick={() => askNote(`Kết luận xử lý nghi vấn – ${it.employeeName}`, 'Kết luận xử lý', 'Đóng nghi vấn',
            (note) => attendanceApi.resolvePhotoReviewItem(selected, it.id, note).then(reloadAll))}>Đóng nghi vấn</Button>
        )}
      </div>
    ) },
  ];

  const r = report.data;
  const reviewerColumns = [
    { key: 'reviewerName', header: 'Người kiểm' },
    { key: 'reviewed', header: 'Đã kiểm' },
    { key: 'passed', header: 'Đạt' },
    { key: 'suspicious', header: 'Nghi vấn' },
  ];
  const suspiciousColumns = [
    { key: 'batchId', header: 'Đợt', render: (it) => `#${it.batchId}` },
    { key: 'employee', header: 'Nhân viên', render: (it) => `${it.employeeCode} – ${it.employeeName}` },
    { key: 'workDate', header: 'Ngày', render: (it) => formatDate(it.workDate) },
    { key: 'note', header: 'Ghi chú nghi vấn', render: (it) => (<>{it.note}<span className="block text-xs text-slate-400">{it.reviewedByName} • {formatDateTime(it.reviewedAt)}</span></>) },
    { key: 'resolved', header: 'Xử lý', render: (it) => (it.resolvedAt ? `Đã đóng: ${it.resolutionNote}` : 'Chưa xử lý') },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">Hậu kiểm ảnh chấm công</h1>
          <p className="text-sm text-slate-500 mt-0.5">
            HR lấy mẫu ngẫu nhiên các lượt chấm, xem ảnh minh chứng và ghi kết quả. Mỗi lượt kiểm và mỗi lượt xem ảnh đều được lưu lịch sử.
          </p>
        </div>
        {tab === 'batches' && selected === null && <Button icon={Plus} onClick={() => setCreateOpen(true)}>Tạo đợt hậu kiểm</Button>}
      </div>

      <Tabs tabs={[{ key: 'batches', label: 'Đợt hậu kiểm', count: batches.data?.length }, { key: 'report', label: 'Báo cáo hậu kiểm' }]}
        active={tab} onChange={(k) => { setTab(k); setSelected(null); }} />

      {tab === 'batches' && selected === null && (
        <div className={box}>
          <DataTable columns={batchColumns} {...batches} rows={batches.data} onRetry={batches.reload} emptyTitle="Chưa có đợt hậu kiểm nào" />
        </div>
      )}

      {tab === 'batches' && selected !== null && (
        <div className="space-y-4">
          <Button variant="ghost" icon={ArrowLeft} onClick={() => { setSelected(null); batches.reload(); }}>Quay lại danh sách đợt</Button>
          {detail.error && <ErrorMessage message={detail.error.message} onRetry={detail.reload} />}
          {actionError && <ErrorMessage message={actionError} />}
          {detail.data && (
            <>
              <div className="rounded-xl border border-blue-100 bg-blue-50 p-4 text-sm text-blue-900">
                <b>Đợt #{detail.data.id}</b> • {formatDate(detail.data.fromDate)} – {formatDate(detail.data.toDate)} • lấy {detail.data.sampleSize}/{detail.data.populationSize} lượt ({detail.data.samplePercent}%)
                {detail.data.note && <> • {detail.data.note}</>}
                <p className="mt-1 text-xs">Không lấy mẫu lượt chấm của chính người tạo đợt. Nghi vấn chỉ là dấu hiệu để hỏi lại nhân viên và quản lý, không phải kết luận kỷ luật.</p>
              </div>
              <div className={box}>
                <DataTable columns={itemColumns} rows={detail.data.items} loading={detail.loading} emptyTitle="Đợt không có lượt nào" />
              </div>
            </>
          )}
        </div>
      )}

      {tab === 'report' && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-end gap-3">
            <InputField label="Từ ngày" type="date" value={rFrom} onChange={(e) => e.target.value && setRFrom(e.target.value)} />
            <InputField label="Đến ngày" type="date" value={rTo} onChange={(e) => e.target.value && setRTo(e.target.value)} />
            <p className="text-xs text-slate-500 pb-2">Tính theo ngày tạo đợt hậu kiểm.</p>
          </div>
          {report.error && <ErrorMessage message={report.error.message} onRetry={report.reload} />}
          {r && (
            <>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                <StatCard title="Số đợt / lượt đã lấy mẫu" value={`${r.batchCount} / ${r.sampled}`} icon={ClipboardCheck} color="blue" />
                <StatCard title="Đã kiểm" value={`${r.reviewed}`} subtitle={`${r.pending} lượt còn chờ`} icon={CheckCircle2} color="emerald" />
                <StatCard title="Đạt / Nghi vấn" value={`${r.passed} / ${r.suspicious}`} subtitle={`${r.openSuspicious} nghi vấn chưa xử lý`} icon={AlertTriangle} color="amber" />
                <StatCard title="Tỷ lệ nghi vấn" value={`${r.suspiciousRate}%`} subtitle="trên số lượt đã kiểm" icon={ShieldCheck} color="rose" />
              </div>
              <div className={box}>
                <div className="p-4 border-b border-slate-100"><h3 className="text-base font-bold text-slate-800">Theo người kiểm</h3></div>
                <DataTable columns={reviewerColumns} rows={r.byReviewer} rowKey="reviewerName" emptyTitle="Chưa có lượt kiểm nào trong khoảng này" />
              </div>
              <div className={box}>
                <div className="p-4 border-b border-slate-100"><h3 className="text-base font-bold text-slate-800">Các đợt trong kỳ</h3></div>
                <DataTable columns={batchColumns.filter((c) => c.key !== 'actions')} rows={r.batches} emptyTitle="Chưa có đợt nào" />
              </div>
              <div className={box}>
                <div className="p-4 border-b border-slate-100"><h3 className="text-base font-bold text-slate-800">Lượt nghi vấn</h3></div>
                <DataTable columns={suspiciousColumns} rows={r.suspiciousItems} emptyTitle="Không có lượt nghi vấn" />
              </div>
            </>
          )}
        </div>
      )}

      <FormModal
        isOpen={createOpen}
        title="Tạo đợt hậu kiểm"
        description="Hệ thống chọn ngẫu nhiên các lượt chấm QR còn ảnh (chưa quá 3 tháng) trong khoảng ngày, chưa từng được hậu kiểm. Khuyến nghị 2–5% mỗi tuần."
        fields={[
          { name: 'fromDate', label: 'Từ ngày', type: 'date', required: true, half: true },
          { name: 'toDate', label: 'Đến ngày', type: 'date', required: true, half: true },
          { name: 'percent', label: 'Tỷ lệ lấy mẫu (%)', type: 'number', min: 0.5, max: 100, step: 0.5, required: true, half: true },
          { name: 'note', label: 'Ghi chú (tuỳ chọn)', type: 'textarea' },
        ]}
        initial={{ fromDate: addDays(today, -7), toDate: addDays(today, -1), percent: 3 }}
        submitLabel="Tạo và lấy mẫu"
        onClose={() => setCreateOpen(false)}
        onSubmit={async (v) => {
          const res = await attendanceApi.createPhotoReview({
            fromDate: v.fromDate, toDate: v.toDate, percent: Number(v.percent), note: v.note?.trim() || undefined,
          });
          await batches.reload();
          setSelected(res.id);
        }}
      />

      <PhotoModal target={photoOf} onClose={() => setPhotoOf(null)} />

      <PromptDialog
        isOpen={Boolean(prompt)}
        title={prompt?.title}
        label={prompt?.label}
        confirmLabel={prompt?.confirmLabel}
        confirmVariant={prompt?.variant}
        onClose={() => setPrompt(null)}
        onSubmit={(text) => prompt.run(text)}
      />
    </div>
  );
}

export default PhotoReviewPage;
