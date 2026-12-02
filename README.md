# Enterprise HR & Automated Payroll System

Hệ thống quản lý nhân sự doanh nghiệp và tính lương tự động (Topic 9, môn Công nghệ phần mềm).
Số hóa quy trình: hồ sơ nhân sự → chấm công/nghỉ phép → tính lương, thuế, bảo hiểm → xuất phiếu lương PDF,
thay cho quản lý thủ công bằng Excel.

## Tính năng

| Mức | Nội dung |
|---|---|
| **MVP (bắt buộc)** | Hồ sơ nhân sự và onboarding · Chấm công tại quầy (máy quầy quét QR cá nhân trên điện thoại + chụp ảnh minh chứng; ảnh lưu 3 tháng, HR hậu kiểm ngẫu nhiên) · Nghỉ phép (PTO) kèm duyệt 1 cấp · Engine tính lương, bảo hiểm, thuế TNCN · Phiếu lương PDF · Xác thực JWT + phân quyền RBAC |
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

- Frontend chỉ gọi Backend. Hợp đồng API nằm ở [docs/openapi-spec.yaml](docs/openapi-spec.yaml) (Contract-First: đổi API phải sửa file này trước rồi mới sửa code).
- Tham số pháp luật (biểu thuế, tỷ lệ bảo hiểm, hệ số OT) lưu trong cấu hình theo ngày hiệu lực, không hard-code.

Công nghệ:

| Thành phần | Công nghệ |
|---|---|
| Backend | Java 21, Spring Boot 4.1.1, Spring Security (JWT), JdbcTemplate, Flyway (`V1`–`V32`) |
| Database | PostgreSQL 16, 56 bảng nghiệp vụ (trigger khóa kỳ lương, ràng buộc hiệu lực theo ngày) |
| Frontend | React 18, Vite 6, React Router 7, Tailwind CSS |
| Job nền | `@Scheduled` trong backend: sinh phiếu lương PDF (30 giây/lần), gửi email trong hàng đợi (10 giây/lần), bảo trì hằng ngày 00:05 (chốt nghỉ việc tới hạn, trạng thái hợp đồng, điều chuyển tương lai, cấp phép năm), xóa nội dung ảnh chấm công quá 3 tháng (00:20) |
| PDF | Backend `SimplePdf` (phiếu lương lưu trữ) + `jspdf`/`html2canvas` ở trình duyệt (hợp đồng, phiếu lương in) |
| Triển khai | Docker Compose: `db`, `backend`, `frontend` (nginx proxy `/api`), `mailpit` (hộp thư giả cho demo) |

## Chạy trên máy

Yêu cầu: Docker và Docker Compose.

```bash
cp .env.example .env          # điền DB_PASSWORD và APP_JWT_SECRET (openssl rand -base64 48)
docker compose up -d --build
```

| Dịch vụ | Địa chỉ |
|---|---|
| Web | `http://localhost:3000` (đổi bằng `FRONTEND_PORT`) |
| API | `http://localhost:8000/api/v1` (đổi bằng `BACKEND_PORT`). Cổng này **chỉ mở trên máy chủ** (`127.0.0.1`); máy khác trong mạng gọi API qua web `http://<IP-máy>:3000/api/v1`. Cần mở ra ngoài thì đặt `BACKEND_BIND=0.0.0.0` |
| Tài liệu API | `docs/openapi-spec.yaml`; Swagger UI `http://localhost:8000/swagger-ui.html` chỉ bật khi đặt `API_DOCS_ENABLED=true` |

Nạp dữ liệu demo: tự động khi backend khởi động lần đầu (Flyway `V20`–`V32`): 100 nhân viên, tài khoản các vai trò, phòng ban,
biểu thuế, bảo hiểm, lịch lễ 2026–2027, lịch sử chấm công và 4 kỳ lương đã khóa (08–11/2026; kỳ 11/2026 do bộ nạp dữ liệu demo chốt sau khi khởi động).

Email: hệ thống gửi email (đơn nghỉ/OT được duyệt hoặc từ chối, phiếu lương mới, cảnh báo hợp đồng sắp hết hạn) qua hàng đợi `email_log`.
Khi phát triển/demo dùng **Mailpit** (hộp thư giả, đã có trong `docker compose`), không gửi ra ngoài. Mỗi người xem thư của mình ở mục **Email** (trang Hộp thư, `/mailbox`):
backend đọc Mailpit qua mạng nội bộ (`MAILBOX_API_URL`) và chỉ trả thư gửi tới email của tài khoản đang đăng nhập. Giao diện Mailpit `http://localhost:8025` (xem mọi thư) chỉ mở cho chính máy chủ để quản trị/kiểm thử.
Dùng SMTP thật: đặt `MAIL_HOST`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_SMTP_AUTH`, `MAIL_STARTTLS`, `MAIL_FROM`; để trống `MAILBOX_API_URL` và đặt `VITE_MAIL_URL` thành webmail của công ty. Người dùng tắt nhận email trong mục Thông báo.

Bảo mật dữ liệu: CCCD và số tài khoản ngân hàng của nhân viên được **mã hóa AES-256-GCM** khi lưu CSDL (tự mã hóa dữ liệu cũ khi khởi động).

Đăng nhập: khóa tạm tài khoản sau 5 lần sai và giới hạn 50 lần sai / 15 phút / IP. IP client chỉ được đọc từ header `X-Real-IP`/`X-Forwarded-For` khi request đi qua proxy tin cậy (`HRFLOW_TRUSTED_PROXIES`, mặc định loopback + dải nội bộ Docker), nên không thể giả IP để vượt giới hạn.
Khi triển khai thật hãy đặt khóa riêng `APP_DATA_KEY` (Base64 của ≥ 32 byte ngẫu nhiên, `openssl rand -base64 48`); đổi khóa sẽ không đọc lại được dữ liệu cũ nên cần sao lưu khóa.

Sao lưu / khôi phục dữ liệu:

```bash
docker compose exec db pg_dump -U hr_payroll -d hr_payroll -Fc > backup.dump                     # sao lưu
docker compose stop backend
docker compose exec -T db pg_restore -U hr_payroll -d hr_payroll --clean --if-exists < backup.dump  # khôi phục
docker compose start backend
```

Tài khoản demo (mật khẩu `password123`; dữ liệu tạo bởi migration Flyway `V20`–`V22`, tên miền email đổi sang `@hnqmedia.com` ở `V32`):

| Vai trò | Email | Ghi chú |
|---|---|---|
| Admin | `admin@hnqmedia.com` | Quản trị kỹ thuật, không gắn hồ sơ nhân viên, không có quyền payroll |
| HR | `nv004@hnqmedia.com` | HR Lead; grant payroll `VIEW`, `PREPARE` |
| Manager (Giám đốc) | `nv001@hnqmedia.com` | Grant payroll `APPROVE` |
| Manager (Finance) | `nv003@hnqmedia.com` | Grant payroll `VIEW` (đối soát, V25), `LOCK` |
| Manager (Lead) | `nv008@hnqmedia.com` | Lead Content, duyệt PTO/OT của team |
| Employee | `nv009@hnqmedia.com` | Nhân viên Content |
| Máy chấm công tại quầy | `kiosk.letan@hnqmedia.com` | Tài khoản thiết bị `KIOSK` (V22), gắn điểm "Quầy lễ tân", chỉ vào được `/kiosk` |

Quy ước: email nhân viên = `<mã nhân viên viết thường>@hnqmedia.com` (NV001 … NV100).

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

Báo cáo kiểm thử gần nhất: [docs/test_report_final_2026-11-29.md](docs/test_report_final_2026-11-29.md) (lần 1, trước khi sửa: [docs/test_report_full_2026-11-29.md](docs/test_report_full_2026-11-29.md)). Báo cáo này chụp trạng thái ngày 29/11 (44 unit test); số liệu mới nhất: **57 unit test, 379 ca Playwright (335 API + 44 giao diện), 877 ca hồi quy Python, độ phủ 90,3%** (CI lần chạy #82, 02/12/2026). Tổng kết sản phẩm: báo cáo cuối kỳ [docs/BaoCao_CuoiKi_CNPM_HRFlow_v3.docx](docs/BaoCao_CuoiKi_CNPM_HRFlow_v3.docx).

CI (GitHub Actions, `.github/workflows/ci.yml`) tự chạy 4 job mỗi lần push lên `dev`/`main`: build + unit test backend, build + audit frontend, Playwright (API + UI) kèm kiểm tra độ phủ ≥ 60%, và build Docker image.

## Quy trình làm việc

Nhóm làm theo **Scrum** với **3 sprint** (S1 07/09–04/10, S2 05/10–01/11, S3 02/11–02/12/2026), theo dõi công việc trên **bảng Kanban**. Product Backlog, kế hoạch sprint, Kanban, Q&A log, nhật ký đóng góp cá nhân (PCL) và nhật ký sử dụng AI nằm trong [`docs/quan_ly_du_an/`](docs/quan_ly_du_an/README.md).

## Quy trình Git

- `main`: nhánh ổn định dùng để demo và nộp bài. **Chỉ trưởng nhóm** merge `dev` vào `main`, và chỉ khi CI trên `dev` xanh cả 4 job.
- `dev`: nhánh phát triển chung. Đầu dự án nhóm dùng nhánh `feature/…` và Pull Request (PR #2); từ 17/11/2026 nhóm làm trực tiếp trên `dev` theo khu vực code của từng người (xem `docs/quan_ly_du_an/qa_log.md` Q-17): `git pull` trước khi làm, chỉ sửa file trong khu vực của mình, không `push --force`, không sửa migration cũ.
- Cổng chất lượng là CI, không có bước reviewer duyệt từng commit: sau khi push, nếu CI chưa xanh thì **người push tự xem log và sửa tiếp** đến khi xanh; lỗi nghiệp vụ được trưởng nhóm kiểm tra lại và tái kiểm thử thủ công.
- Commit theo Conventional Commits: `feat(payroll): ...`, `fix(auth): ...`, `docs: ...`.
- Không commit secret: `.env` đã được ignore.


## Tài liệu

| File | Nội dung |
|---|---|
| [docs/SRS.md](docs/SRS.md) | Đặc tả yêu cầu phần mềm |
| [docs/openapi-spec.yaml](docs/openapi-spec.yaml) | Hợp đồng API (OpenAPI 3.1.0, 154 đường dẫn / 188 thao tác) |
| [docs/company_profile.md](docs/company_profile.md) | Hồ sơ công ty, cơ cấu, chính sách lương/phụ cấp, tuyến duyệt PTO/OT (baseline) |
| [docs/permission_matrix.md](docs/permission_matrix.md) | Ma trận phân quyền vai trò × chức năng (baseline) |
| [docs/payroll_rules.md](docs/payroll_rules.md) | Công thức lương, thuế, bảo hiểm, OT kèm ví dụ số (baseline) |
| [docs/database_design.md](docs/database_design.md) | Thiết kế cơ sở dữ liệu |
| [docs/database-outline.md](docs/database-outline.md) | Phác thảo CSDL ban đầu |
| [docs/payroll_implementation.md](docs/payroll_implementation.md) | Ghi chú cài đặt engine lương |
| [docs/uml/](docs/uml/) và [docs/architecture/](docs/architecture/) | Sơ đồ UML (use case, class, ERD, sequence, activity, state) và luồng nghiệp vụ |
| [docs/test_report_final_2026-11-29.md](docs/test_report_final_2026-11-29.md) | Báo cáo kiểm thử cuối (bằng chứng ảnh trong `docs/evidence/`) |
| [docs/BaoCao_CuoiKi_CNPM_HRFlow_v3.docx](docs/BaoCao_CuoiKi_CNPM_HRFlow_v3.docx) | Báo cáo cuối kỳ (Word) |
| [docs/quan_ly_du_an/](docs/quan_ly_du_an/README.md) | Quản lý dự án: Product Backlog (Gherkin), 3 sprint, Kanban, Q&A log, PCL, AI Audit Log |
| [HuongDanCaiDat.md](HuongDanCaiDat.md) | Hướng dẫn cài đặt và chạy trên máy thành viên |

## Cấu trúc thư mục

```
Enterprise-HR-Payroll/
├── .github/            # workflow CI (ci.yml)
├── backend/            # API Spring Boot, service tính lương, job nền (có Dockerfile)
├── frontend/           # giao diện React + nginx (có Dockerfile)
├── e2e/                # kiểm thử Playwright (API + UI)
├── test/               # kiểm thử hồi quy Python, kiosk
├── docs/               # tài liệu dự án
├── docker-compose.yml
├── .env.example
└── README.md
```

## Nhóm thực hiện

| MSSV | Họ tên | Phụ trách |
|---|---|---|
| 52400074 | Hồ Thị Gia Hân | Trưởng nhóm, Product Owner/Scrum Master; kiến trúc, backend, CSDL, tích hợp, kiểm thử tự động và CI (nhận lại từ giữa tháng 11) |
| 52400266 | Đặng Minh Hiếu | Phần lương (engine tính lương, khóa kỳ), OT, tái kiểm thử chấm công/nghỉ phép/OT |
| 52400267 | Trần Thị Lệ Hoa | Nghiệp vụ công ty, cơ sở dữ liệu (ERD, dữ liệu mẫu), tham số lương, thuế, báo cáo |
| 52400292 | Nguyễn Hoàng Phương Ngân | Giao diện (frontend), ma trận phân quyền, validate dữ liệu |
| 52200021 | Hồ Vinh Quan | Kiểm thử; rời nhóm khoảng giữa tháng 11/2026, phần việc chuyển cho Gia Hân và Minh Hiếu |

Chi tiết đóng góp từng người kèm mã commit: [docs/quan_ly_du_an/pcl_personal_contribution_log.md](docs/quan_ly_du_an/pcl_personal_contribution_log.md).
