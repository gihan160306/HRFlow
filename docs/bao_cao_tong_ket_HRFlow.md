# Báo cáo tổng kết sản phẩm HRFlow – Hệ thống Nhân sự & Tiền lương

Ngày: 29/11/2026 · Đề tài: Topic 9 – HR & Payroll · Phạm vi: chỉ đánh giá sản phẩm

## 1. Tổng quan

HRFlow quản lý toàn bộ vòng đời nhân sự và tính lương cho doanh nghiệp: hồ sơ nhân viên, phòng ban, hợp đồng, chấm công, nghỉ phép, tăng ca (OT), tính lương, thuế TNCN, bảo hiểm, phiếu lương và báo cáo.

| Thành phần | Công nghệ |
|---|---|
| Backend | Spring Boot 4.1.1, Java 21, JdbcTemplate, Flyway (V1–V28) |
| Cơ sở dữ liệu | PostgreSQL 16 (trigger chống sửa nhật ký, khóa kỳ lương) |
| Frontend | React 18, Vite 6, React Router 7, Tailwind |
| Xác thực / phân quyền | JWT có thu hồi (token_version), RBAC, quyền lương VIEW/PREPARE/APPROVE/LOCK |
| Triển khai | Docker Compose (db, backend, frontend/nginx, Mailpit) |
| API | OpenAPI 3.1.0, 143 đường dẫn / 175 thao tác |

### Quản lý dự án

Nhóm làm theo Scrum với 3 sprint (07/09–04/10, 05/10–01/11, 02/11–02/12/2026), theo dõi bằng bảng Kanban. Product Backlog có 51 User Story với tiêu chí chấp nhận Gherkin; 49/51 User Story đã hoàn thành, còn lại báo cáo Word và buổi demo. Nhóm còn 4 thành viên từ giữa tháng 11. Chi tiết, cùng Q&A log, PCL và AI Audit Log: `docs/quan_ly_du_an/`.

## 2. Chức năng đã hoàn thành

| Nhóm | Nội dung chính |
|---|---|
| Nhân sự | Hồ sơ, phòng ban, chức danh, hợp đồng (cảnh báo sắp hết hạn), nghỉ việc |
| Chấm công | Chấm công bằng QR/kiosk, điều chỉnh công, lịch làm việc |
| Nghỉ phép | Quỹ phép tự cấp (12 ngày + 1 ngày mỗi 5 năm), đơn nghỉ, duyệt một cấp theo tuyến (có người dự phòng), điều chỉnh quỹ phép |
| Tăng ca | Đăng ký, duyệt, tính OT theo hệ số |
| Lương | Kỳ lương, bảng lương chi tiết 39 cột, thuế TNCN, BHXH/BHYT/BHTN, phụ cấp, thu nhập khác, khóa kỳ, mở lại kỳ |
| Xuất file | Excel (.xlsx) bảng lương và báo cáo, CSV có BOM tiếng Việt |
| Email | Hàng đợi `email_log`, gửi khi đơn được duyệt/từ chối, có phiếu lương mới, hợp đồng sắp hết hạn; người dùng tắt nhận email được |
| Bảo mật dữ liệu | CCCD và số tài khoản mã hóa AES-256-GCM, tự mã hóa dữ liệu cũ; khóa tạm tài khoản và giới hạn đăng nhập sai theo IP |
| Quản trị | Tài khoản, phân quyền, tuyến duyệt, nhật ký hệ thống (lọc theo người thực hiện, hành động, đối tượng, kết quả, ngày), thông báo |

## 3. Kết quả kiểm thử

| Loại kiểm thử | Số ca | Kết quả |
|---|---|---|
| Unit test (JUnit) | 57 | 57 đạt (chạy lại 29/11 sau đợt sửa 5 lỗi còn lại) |
| Playwright – API | 313 | 313 đạt (CI #67, sau đợt sửa) |
| Playwright – giao diện (Chromium) | 44 | 44 đạt (CI #67, sau đợt sửa) |
| Bộ hồi quy Python mở rộng (t1–t8) | 877 | 877 đạt |
| Độ phủ code (JaCoCo, gộp tích hợp) | – | 90,3% dòng code (yêu cầu ≥ 60%) |
| OpenAPI 3.1 | – | Hợp lệ (openapi-spec-validator) |
| Lỗ hổng thư viện frontend | – | 0 (mức high trở lên) |

Chi tiết từng ca: `docs/test_report_final_2026-11-29.md`.

> Sau khi sửa 5 lỗi còn lại (Mục 4.1): unit test, build frontend và Playwright (357/357, CI #67) đã chạy lại và đạt. Bộ hồi quy Python và số đo độ phủ 90,3% là của lần chạy trước đợt sửa; CI #67 vẫn đạt ngưỡng độ phủ ≥ 60%.

Phân bố bộ Python: xác thực 51, nhân sự 125, vận hành 89, lương 72, thu nhập khác 16, toàn vẹn và bảo mật 143, luồng nghiệp vụ 338, email và mã hóa 43.

CI GitHub Actions (lần chạy #67, commit `076ed91`): 4/4 job đạt – Backend, Frontend, Playwright (API + UI, kiểm tra độ phủ ≥ 60%), Docker build.

## 4. Các lỗi và cải tiến đã xử lý trong đợt này

| Vấn đề | Cách xử lý |
|---|---|
| Gửi trùng đơn nghỉ khi bấm đồng thời | Khóa dòng nhân viên khi tạo đơn |
| Điều chỉnh quỹ phép làm số dư âm, nhân viên không tồn tại gây lỗi 500 | Kiểm tra số dư, trả 404 |
| Thiếu quy tắc phân quyền sớm cho một số endpoint HR/ADMIN | Thêm vào cấu hình bảo mật, trả 403 trước 422 |
| Nginx trả 502 sau khi backend khởi động lại | Phân giải DNS động trong cấu hình nginx |
| Form tạo nhân viên bị trình duyệt chặn thông báo mặc định | Tắt kiểm tra mặc định, dùng thông báo tiếng Việt từng trường |
| CSV tiếng Việt lỗi font, cần Excel | Xuất .xlsx thật, CSV thêm BOM |
| Docker build lỗi trên GitHub (thiếu quyền chạy `mvnw`) | Cấp quyền thực thi trong Dockerfile |
| Báo cáo độ phủ sai (29%) do lệch class | Đối chiếu với đúng class trong container, đo lại được 90,3% |
| CI #66 đỏ: test email EM-11..14 hết thời gian chờ vì ~290 email phiếu lương demo xếp hàng trước | Test chờ hàng đợi email gửi hết trước khi chạy; CI #67 xanh |

### 4.1. Năm lỗi còn lại sau kiểm thử (đã sửa)

| STT | Lỗi | Mức độ | Cách xử lý |
|---|---|---|---|
| 1 | Chấm dứt hợp đồng với ngày ở tương lai chuyển `TERMINATED` ngay | Cao | Ngày chấm dứt ở tương lai chỉ được ghi nhận; job hằng ngày chuyển `TERMINATED` khi tới ngày (giống nghỉ việc nhân viên) |
| 2 | Lương cơ bản bằng 0 vẫn được chấp nhận (PART_TIME/INTERN) | Trung bình | Từ chối lương ≤ 0 khi tạo/gia hạn hợp đồng và thêm bản ghi lương, cả backend và form giao diện |
| 3 | Quy tắc MST 13 số không thống nhất (giao diện cho qua, backend báo lỗi 422) | Trung bình | Một quy tắc chung `Validate.taxCode`: 10 số, 13 số hoặc `10 số-3 số`, trùng với giao diện |
| 4 | Thiếu bộ lọc nhật ký theo người thực hiện | Trung bình | Thêm tham số `actor` cho `/api/v1/audit-logs`, ô lọc trên trang Nhật ký, cập nhật OpenAPI |
| 5 | Giới hạn đăng nhập theo IP bị vượt qua bằng header `X-Forwarded-For` giả | Cao (bảo mật) | Chỉ tin header từ proxy tin cậy (`HRFLOW_TRUSTED_PROXIES`), đọc XFF từ phải sang trái, đăng nhập đúng không xóa bộ đếm, cổng backend chỉ mở trên `127.0.0.1` |

## 5. Đối chiếu yêu cầu đề tài

| Yêu cầu | Trạng thái |
|---|---|
| Hồ sơ nhân sự, phòng ban, hợp đồng | Đạt |
| Chấm công, nghỉ phép, tăng ca | Đạt |
| Tính lương, thuế, bảo hiểm, xuất Excel | Đạt |
| Phân quyền và nhật ký kiểm toán | Đạt |
| Email service | Đạt (demo bằng Mailpit, dùng SMTP thật bằng cấu hình) |
| Mã hóa dữ liệu nhạy cảm | Đạt (AES-256-GCM) |
| Độ phủ ≥ 60% | Đạt (90,3%) |
| Playwright chạy trong CI | Đạt |
| OpenAPI 3.1 | Đạt |

## 6. Đánh giá

Điểm ước lượng: **khoảng 95/100**.

| Tiêu chí | Điểm |
|---|---|
| Chức năng nghiệp vụ | 28/30 |
| Chất lượng kiểm thử | 20/20 |
| Bảo mật và toàn vẹn dữ liệu | 14/15 |
| Giao diện và trải nghiệm | 13/15 |
| Tài liệu | 10/10 |
| Triển khai và vận hành | 10/10 |

## 7. Hạn chế và hướng phát triển

- **File chuyển khoản lương ngân hàng:** ngoài phạm vi. Dữ liệu cần thiết đã có (số tài khoản mã hóa, lương thực nhận, kỳ lương đã khóa). Chỉ còn thiếu bước xuất theo mẫu từng ngân hàng, giới hạn quyền Finance và ghi nhật ký mỗi lần xuất.
- **Trình duyệt:** giao diện mới kiểm thử trên Chromium, chưa kiểm tra Firefox và Safari.
- **Kiểm thử tải:** chưa có, hiện chỉ có kiểm thử đồng thời cho đơn nghỉ phép.
- **Triển khai thật:** cần đặt khóa `APP_DATA_KEY` riêng (Base64 của ít nhất 32 byte ngẫu nhiên) và sao lưu khóa này; đổi khóa sẽ không đọc lại được dữ liệu cũ. Email thật cần cấu hình SMTP.
- **Chạy kiểm thử cục bộ:** các ca ghi dữ liệu thật nên cần CSDL sạch trước mỗi lần chạy; trên Windows đặt `PYTHONUTF8=1`; bộ Python dùng `HRFLOW_API`, Playwright dùng `BACKEND_URL` (cả hai phải đúng cổng backend).

## 8. Cách chạy lại

| Mục đích | Lệnh |
|---|---|
| Dựng hệ thống | `docker compose up -d --build` |
| Unit test và độ phủ | `cd backend && ./mvnw verify` |
| Playwright | `cd e2e && npm ci && npx playwright install chromium && npx playwright test` |
| Hồi quy Python | `python test/regression/run_all.py` (mặc định gọi `http://localhost:8000/api/v1`, đổi bằng `HRFLOW_API`) |
| Xem email demo | `http://localhost:8025` |
