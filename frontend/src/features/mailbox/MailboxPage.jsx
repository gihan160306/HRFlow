import React, { useState } from 'react';
import { ArrowLeft, Inbox, Mail, MailOpen, RefreshCw } from 'lucide-react';
import useAsync from '../../hooks/useAsync';
import { mailboxApi } from '../../api/recordsApi';
import Button from '../../components/common/Button';
import Pagination from '../../components/common/Pagination';
import Loading from '../../components/common/Loading';
import ErrorMessage from '../../components/common/ErrorMessage';
import EmptyState from '../../components/common/EmptyState';
import { formatDateTime } from '../../utils/formatDate';

const SIZE = 20;

// Nội dung thư hiển thị trong iframe sandbox (không chạy script); liên kết mở ở tab mới.
const frameDoc = (m) => {
  const body = m.html || `<pre style="white-space:pre-wrap;font:14px Arial,sans-serif">${String(m.text || '')
    .replace(/&/g, '&amp;').replace(/</g, '&lt;')}</pre>`;
  return `<!doctype html><html><head><meta charset="utf-8"><base target="_blank"></head><body style="margin:16px;font:14px Arial,sans-serif;color:#1e293b">${body}</body></html>`;
};

function MessageView({ id, onBack }) {
  const { data, loading, error, reload } = useAsync(() => mailboxApi.get(id), [id]);
  if (loading) return <Loading />;
  if (error) return <div className="p-4"><ErrorMessage message={error.message} onRetry={reload} /></div>;
  return (
    <div className="flex flex-col h-full">
      <div className="px-5 py-4 border-b border-slate-100">
        <button type="button" onClick={onBack} className="lg:hidden mb-3 inline-flex items-center text-sm font-semibold text-blue-600">
          <ArrowLeft className="w-4 h-4 mr-1" /> Quay lại hộp thư
        </button>
        <h2 className="text-lg font-bold text-slate-900 break-words">{data.subject}</h2>
        <p className="text-sm text-slate-500 mt-1 break-all">Từ: {data.from}</p>
        <p className="text-sm text-slate-500 break-all">Đến: {data.to}</p>
        <p className="text-xs text-slate-400 mt-1">{formatDateTime(data.date)}</p>
      </div>
      <iframe
        title={data.subject || 'Nội dung thư'}
        sandbox="allow-popups allow-popups-to-escape-sandbox"
        srcDoc={frameDoc(data)}
        className="w-full flex-1 min-h-[420px] bg-white"
      />
    </div>
  );
}

export function MailboxPage() {
  const [page, setPage] = useState(0);
  const [openId, setOpenId] = useState(null);
  const status = useAsync(() => mailboxApi.status(), []);
  const enabled = Boolean(status.data?.enabled);
  const { data, loading, error, reload } = useAsync(() => mailboxApi.list({ page, size: SIZE }), [page], { enabled });

  const open = (m) => {
    setOpenId(m.id);
    // Mailpit đánh dấu đã đọc khi mở thư; cập nhật ngay trên danh sách.
    m.read = true;
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">Hộp thư</h1>
          <p className="text-sm text-slate-500 mt-0.5 break-all">
            Email HRFlow gửi tới {status.data?.address ? <b className="text-slate-700">{status.data.address}</b> : 'bạn'}.
          </p>
        </div>
        {enabled && <Button variant="outline" icon={RefreshCw} onClick={reload}>Tải lại</Button>}
      </div>

      {status.loading ? <Loading />
        : status.error ? <ErrorMessage message={status.error.message} onRetry={status.reload} />
          : !enabled ? (
            <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm">
              <EmptyState title="Hộp thư demo chưa bật" description="Hệ thống đang gửi email qua máy chủ thư thật, hãy xem thư trong hộp thư công ty của bạn." />
            </div>
          ) : (
            <div className="grid lg:grid-cols-[minmax(0,2fr)_minmax(0,3fr)] gap-4">
              <div className={`bg-white rounded-2xl border border-slate-200/80 shadow-sm overflow-hidden ${openId ? 'hidden lg:block' : ''}`}>
                {loading ? <Loading /> : error ? <div className="p-4"><ErrorMessage message={error.message} onRetry={reload} /></div>
                  : !data?.content?.length ? <EmptyState icon={Inbox} title="Hộp thư trống" description="Chưa có email nào gửi tới bạn." className="border-0" />
                    : (
                      <ul className="divide-y divide-slate-100">
                        {data.content.map((m) => {
                          const Icon = m.read ? MailOpen : Mail;
                          return (
                            <li key={m.id}>
                              <button
                                type="button"
                                onClick={() => open(m)}
                                className={`w-full text-left px-5 py-4 flex gap-3 hover:bg-slate-50 ${openId === m.id ? 'bg-slate-100' : m.read ? '' : 'bg-blue-50/40'}`}
                              >
                                <Icon className={`w-4 h-4 mt-1 shrink-0 ${m.read ? 'text-slate-300' : 'text-blue-600'}`} />
                                <span className="flex-1 min-w-0">
                                  <span className={`block text-sm truncate ${m.read ? 'text-slate-700' : 'font-bold text-slate-900'}`}>{m.subject}</span>
                                  {m.snippet && <span className="block text-sm text-slate-500 mt-0.5 line-clamp-2">{m.snippet}</span>}
                                  <span className="block text-xs text-slate-400 mt-1">{formatDateTime(m.createdAt)}</span>
                                </span>
                              </button>
                            </li>
                          );
                        })}
                      </ul>
                    )}
                {data && <Pagination currentPage={page + 1} totalPages={data.totalPages} totalItems={data.totalElements} pageSize={SIZE} onPageChange={(p) => { setPage(p - 1); setOpenId(null); }} />}
              </div>

              <div className={`bg-white rounded-2xl border border-slate-200/80 shadow-sm overflow-hidden ${openId ? '' : 'hidden lg:block'}`}>
                {openId ? <MessageView id={openId} onBack={() => setOpenId(null)} />
                  : <EmptyState icon={MailOpen} title="Chọn một thư để đọc" description="Nội dung thư sẽ hiện ở đây." className="border-0 h-full" />}
              </div>
            </div>
          )}
    </div>
  );
}

export default MailboxPage;
