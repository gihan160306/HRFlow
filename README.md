# Enterprise HR & Automated Payroll System

Hệ thống quản lý nhân sự doanh nghiệp và tính lương tự động (Topic 9, môn Công nghệ phần mềm).
Số hóa quy trình: hồ sơ nhân sự → chấm công/nghỉ phép → tính lương, thuế, bảo hiểm → xuất phiếu lương PDF,
thay cho quản lý thủ công bằng Excel.

## Tính năng

| Mức | Nội dung |
|---|---|
| **MVP (bắt buộc)** | Hồ sơ nhân sự và onboarding · Chấm công tại quầy (máy quầy quét QR cá nhân trên điện thoại + chụp ảnh minh chứng) · Nghỉ phép (PTO) kèm duyệt 1 cấp · Engine tính lương, bảo hiểm, thuế TNCN · Phiếu lương PDF · Xác thực JWT + phân quyền RBAC |
| **Mở rộng** | Tăng ca (OT) · Hợp đồng và cảnh báo hết hạn · Phụ cấp/khấu trừ · Cổng tự phục vụ (ESS) · Dashboard và báo cáo · Audit trail nâng cao · Thông báo/email |

Vai trò: `Employee`, `Manager`, `HR`, `Admin`. Chi tiết quyền: [docs/permission_matrix.md](docs/permission_matrix.md).

## Kiến trúc

```mermaid
graph LR
    FE["Frontend (Web Responsive)"] -->|"REST/JSON + JWT"| BE["Backend API"]
    BE --> DB[(Database)]
    BE --> WK["Background worker<br/>(email, PDF)"]
    WK --> DB
```

- Frontend chỉ gọi Backend. Hợp đồng API nằm ở [docs/openapi-spec.yaml](docs/openapi-spec.yaml) (Contract-First, đổi API phải sửa file này trước, qua Pull Request).
- Tham số pháp luật (biểu thuế, tỷ lệ bảo hiểm, hệ số OT) lưu trong cấu hình theo ngày hiệu lực, không hard-code.

Công nghệ:

| Thành phần | Công nghệ |
|---|---|
| Backend | Java 21, Spring Boot 3, Spring Security (JWT), JdbcTemplate, Flyway |
| Database | PostgreSQL 16 (trigger khóa kỳ lương, ràng buộc hiệu lực theo ngày) |
| Frontend | React 18, Vite 6, React Router 7, Tailwind CSS |
| Job nền | `@Scheduled` trong backend: sinh phiếu lương PDF (30 giây/lần), bảo trì hằng ngày 00:05 (chốt nghỉ việc tới hạn, trạng thái hợp đồng, điều chuyển tương lai, cấp phép năm) |
| PDF | Backend `SimplePdf` (phiếu lương lưu trữ) + `jspdf`/`html2canvas` ở trình duyệt (hợp đồng, phiếu lương in) |
| Triển khai | Docker Compose: `db`, `backend`, `frontend` (nginx proxy `/api`), `mailpit` (profile dev) |

## Chạy trên máy

Yêu cầu: Docker và Docker Compose.

```bash
cp .env.example .env          # điền DB_PASSWORD và APP_JWT_SECRET (openssl rand -base64 48)
docker compose up -d --build
```

| Dịch vụ | Địa chỉ |
|---|---|
| Web | `http://localhost:3000` (đổi bằng `FRONTEND_PORT`) |
| API | `http://localhost:8000/api/v1` (đổi bằng `BACKEND_PORT`) |
| Tài liệu API | `docs/openapi-spec.yaml`; Swagger UI `http://localhost:8000/swagger-ui.html` chỉ bật khi đặt `API_DOCS_ENABLED=true` |

Nạp dữ liệu demo: tự động khi backend khởi động lần đầu (Flyway `V20`–`V26`): 100 nhân viên, tài khoản các vai trò, phòng ban,
biểu thuế, bảo hiểm, lịch lễ 2026–2027, lịch sử chấm công và 3 kỳ lương đã khóa (08–10/2026).

Email: hệ thống gửi email (đơn nghỉ/OT được duyệt hoặc từ chối, phiếu lương mới, cảnh báo hợp đồng sắp hết hạn) qua hàng đợi `email_log`.
Khi phát triển/demo dùng **Mailpit** (hộp thư giả, đã có trong `docker compose`): xem thư tại `http://localhost:8025`, không gửi ra ngoài.
Dùng SMTP thật: đặt `MAIL_HOST`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_SMTP_AUTH`, `MAIL_STARTTLS`, `MAIL_FROM`. Người dùng tắt nhận email trong mục Thông báo.

Bảo mật dữ liệu: CCCD và số tài khoản ngân hàng của nhân viên được **mã hóa AES-256-GCM** khi lưu CSDL (tự mã hóa dữ liệu cũ khi khởi động).
Khi triển khai thật hãy đặt khóa riêng `APP_DATA_KEY` (Base64 của ≥ 32 byte ngẫu nhiên, `openssl rand -base64 48`); đổi khóa sẽ không đọc lại được dữ liệu cũ nên cần sao lưu khóa.

Sao lưu / khôi phục dữ liệu:

```bash
docker compose exec db pg_dump -U hr_payroll -d hr_payroll -Fc > backup.dump                     # sao lưu
docker compose stop backend
docker compose exec -T db pg_restore -U hr_payroll -d hr_payroll --clean --if-exists < backup.dump  # khôi phục
docker compose start backend
```

Tài khoản demo (mật khẩu `password123`; dữ liệu tạo bởi migration Flyway `V20`/`V21`):

| Vai trò | Email | Ghi chú |
|---|---|---|
| Admin | `admin@hnqmedia.example` | Quản trị kỹ thuật, không gắn hồ sơ nhân viên, không có quyền payroll |
| HR | `nv004@hnqmedia.example` | HR Lead; grant payroll `VIEW`, `PREPARE` |
| Manager (Giám đốc) | `nv001@hnqmedia.example` | Grant payroll `APPROVE` |
| Manager (Finance) | `nv003@hnqmedia.example` | Grant payroll `VIEW` (đối soát, V25), `LOCK` |
| Manager (Lead) | `nv008@hnqmedia.example` | Lead Content, duyệt PTO/OT của team |
| Employee | `nv009@hnqmedia.example` | Nhân viên Content |

Quy ước: email nhân viên = `<mã nhân viên viết thường>@hnqmedia.example` (NV001 … NV100).

Lệnh hay dùng:

```bash
docker compose logs -f backend   # xem log
docker compose down              # tắt, giữ dữ liệu
docker compose down -v           # tắt và XÓA dữ liệu
```

## Kiểm thử

| Lệnh | Phạm vi |
|---|---|
| `cd backend && ./mvnw test` | Unit test engine lương, thuế, bảo hiểm, OT, chấm công, khấu trừ, phép năm, mã hóa, email (kèm báo cáo độ phủ JaCoCo tại `backend/target/site/jacoco`) |
| `cd e2e && npm ci && npx playwright install chromium && npx playwright test` | **Playwright**: kiểm thử tích hợp API (xác thực, ma trận phân quyền, nhân sự, nghỉ phép, OT, lương, email, mã hóa) và giao diện (đăng nhập, phân quyền menu, form, mobile). Chạy trên hệ thống đang chạy (`docker compose up`); biến `BASE_URL`, `BACKEND_URL`, `MAILPIT_URL` |
| Độ phủ code (unit + tích hợp) | Dựng bằng `docker compose -f docker-compose.yml -f docker-compose.coverage.yml up -d --build`, chạy Playwright, rồi `cd backend && ./mvnw jacoco:dump@dump-it jacoco:merge@merge-all jacoco:report@report-all jacoco:check@check-all` (ngưỡng tối thiểu 60% dòng code; trước bước `report` cần giải nén `BOOT-INF/classes` từ `/app/app.jar` trong container vào `backend/target/classes` — xem `.github/workflows/ci.yml`). Kết quả đo ngày 29/11/2026: **90,3%** dòng code |
| `python test/kiosk_attendance_api_test.py` | Kiểm thử API chấm công tại quầy (cần backend đang chạy, `HRFLOW_API=http://localhost:8000/api/v1`) |
| `python test/regression/tN_*.py` (N = 1…8) | Bộ hồi quy mở rộng bằng Python (~880 ca): phân quyền, validate, luồng PTO/OT/lương, toàn vẹn CSDL, bảo mật, đồng thời, email, mã hóa. Ghi dữ liệu thật: sao lưu CSDL trước và khôi phục giữa các nhóm |
| `cd frontend && npm run build && npm audit --omit=dev` | Build production và kiểm tra lỗ hổng thư viện |

Báo cáo kiểm thử gần nhất: [docs/test_report_full_2026-11-29.md](docs/test_report_full_2026-11-29.md).

CI (GitHub Actions, `.github/workflows/ci.yml`) tự chạy build + unit test backend, build + audit frontend và build Docker image khi push/mở Pull Request vào `main`/`dev`; không merge nếu CI đỏ.

## Quy trình Git

- `main`: nhánh ổn định, chỉ cập nhật qua Pull Request.
- Nhánh làm việc: `feature/<mã-FR>-<mô-tả>`, `fix/<mô-tả>`, `docs/<mô-tả>`.
- Mỗi PR cần ít nhất 1 reviewer duyệt và CI xanh trước khi merge.
- Commit theo Conventional Commits: `feat(payroll): ...`, `fix(auth): ...`, `docs: ...`.
- Không commit secret: `.env` đã được ignore.

Chi tiết trong `CONTRIBUTING.md`.

## Tài liệu

| File | Nội dung |
|---|---|
| [docs/SRS.md](docs/SRS.md) | Đặc tả yêu cầu phần mềm |
| [docs/openapi-spec.yaml](docs/openapi-spec.yaml) | Hợp đồng API (OpenAPI 3.0.3) |
| [docs/company_profile.md](docs/company_profile.md) | Hồ sơ công ty, cơ cấu, chính sách lương/phụ cấp, tuyến duyệt PTO/OT (baseline) |
| [docs/permission_matrix.md](docs/permission_matrix.md) | Ma trận phân quyền vai trò × chức năng (baseline) |
| [docs/payroll_rules.md](docs/payroll_rules.md) | Công thức lương, thuế, bảo hiểm, OT kèm ví dụ số (baseline) |
| [docs/database_design.md](docs/database_design.md) | Thiết kế cơ sở dữ liệu |
| `docs/ARCHITECTURE.md` | Kiến trúc và quyết định công nghệ |
| `docs/TEST-PLAN.md` | Kế hoạch và kết quả kiểm thử |
| `docs/RTM.md` | Ma trận truy vết FR → API → test |
| `docs/DEPLOY.md` | Triển khai, backup/restore |
| `docs/sprints/` | Backlog, kế hoạch và retrospective từng sprint |

## Cấu trúc thư mục

```
Enterprise-HR-Payroll/
├── .github/            # workflows CI, PR template, CODEOWNERS
├── backend/            # API, service tính lương, worker
├── frontend/           # giao diện web
├── docker/             # Dockerfile từng dịch vụ
├── docs/               # tài liệu dự án
├── docker-compose.yml
├── .env.example
└── README.md
```

## Nhóm thực hiện

| MSSV | Họ tên | Phụ trách |
|---|---|---|
| 52400074 | Hồ Thị Gia Hân | `TODO` |
| 52400266 | Đặng Minh Hiếu | `TODO` |
| 52400267 | Trần Thị Lệ Hoa | `TODO` |
| 52400292 | Nguyễn Hoàng Phương Ngân | `TODO` |
| 52200021 | Hồ Vinh Quan | `TODO` |
