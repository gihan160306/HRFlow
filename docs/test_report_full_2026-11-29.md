# Báo cáo kiểm thử toàn hệ thống HRFlow — 29/11/2026

> Phạm vi: toàn bộ backend (≈170 API), CSDL PostgreSQL, frontend React, luồng nghiệp vụ đầu-cuối, bảo mật, hiệu năng cơ bản, rà soát mã nguồn.
> Môi trường: nhánh `dev` (commit `5762ee0`), Docker Compose (PostgreSQL 16, backend Spring Boot cổng 8001, frontend nginx cổng 3000), image build 09:15 29/11/2026, dữ liệu demo V20–V25.
> Sau khi kiểm thử, CSDL đã được **khôi phục về đúng trạng thái trước test** (pg_dump lúc 09:30 → pg_restore). Dữ liệu demo không bị thay đổi.

---

## 0. Cập nhật sau khi sửa lỗi (29/11/2026, chiều)

| Bộ kiểm thử | Trước sửa | Sau sửa |
|---|---:|---:|
| Hồi quy API toàn hệ thống (`test/regression/run_all.py`) | 299/349 | **352/352** |
| Bộ KIOSK của nhóm (`test/kiosk_attendance_api_test.py`) | 35/35 | **35/35** |
| Unit test backend | 34/34 | **42/42** (thêm test phép năm, kiểm tra định dạng) |
| `npm audit --omit=dev` | 4 lỗ hổng (1 critical) | **0** |
| Bundle JS chính | 672 KB | **54 KB** (lazy-load theo trang) |

Đã sửa toàn bộ 33 mục P0/P1/P2/giao diện ở Mục 2 (chi tiết thay đổi theo commit), gồm cả lỗi phát hiện thêm khi sửa:
HR chưa có màn hình quỹ phép (đã thêm trang **Quỹ phép nhân viên**), nhãn “yêu cầu hủy đơn” không hiển thị do sai mã `CANCEL_REQUEST`,
`required` của ô nhập không được truyền xuống thẻ input nên mọi form không có kiểm tra bắt buộc phía trình duyệt.

Xuất Excel: bảng lương kỳ xuất ra **file .xlsx thật** (2 sheet: bảng lương chi tiết 39 cột có tiêu đề nhóm, từng loại phụ cấp, bảo hiểm NLĐ, thuế TNCN, thực nhận/thực chi, dòng tổng cộng bằng công thức, khối ký tên; và tổng hợp theo phòng ban). Ba báo cáo (nhân sự, giờ OT, quỹ lương) cũng xuất `.xlsx`. File mẫu: `docs/evidence/mau-bang-luong-2026-10.xlsx`.

Bổ sung hoàn thiện: job nền hằng ngày (nghỉ việc tới hạn, trạng thái hợp đồng, điều chuyển tương lai, cấp phép năm theo thâm niên/tỷ lệ tháng),
lịch lễ 2027 (dự kiến), giới hạn đăng nhập sai theo IP, thông báo lỗi kiểm tra dữ liệu tiếng Việt, header bảo mật nginx, CI GitHub Actions, README.

> Lưu ý khi đọc báo cáo: Mục 1–4 và các cột “Lần 1” là kết quả **trước khi sửa** (giữ lại để đối chiếu). Kết quả hiện tại xem cột **“Lần 2”** ở Phụ lục (Mục 6): toàn bộ ca đều đạt.

**Chủ động bỏ qua trong đợt này (không phải lỗi, là tính năng mở rộng):** phần BHXH doanh nghiệp đóng, file chi lương ngân hàng, mẫu D02-TS,
tờ khai 05/KK-TNCN, quyết toán thuế TNCN — ghi chú chi tiết hiện trạng, dữ liệu cần thêm và cách làm ở **Mục 5**.
Các việc khác chưa làm: import/xuất Excel; quên mật khẩu tự phục vụ (cần máy chủ email thật); 2FA; ca đêm qua nửa đêm; chấm công offline;
cấu hình nửa ngày = 0,5; JWT vẫn lưu `localStorage` (đã giảm rủi ro bằng CSP).

---

## 1. Tóm tắt kết quả (lần kiểm thử đầu, trước khi sửa)

| Hạng mục | Số ca | Đạt | Lỗi | Tỷ lệ |
|---|---:|---:|---:|---:|
| A. Xác thực, phiên, bảo mật chung (API) | 51 | 45 | 6 | 88% |
| B. Nhân sự, hợp đồng, hồ sơ, tài khoản, phòng ban (API) | 123 | 102 | 21 | 83% |
| C. Chấm công, điều chỉnh công, nghỉ phép, OT (API) | 92 | 78 | 14 | 85% |
| D. Kỳ lương, phiếu lương, điều chỉnh, tham số, báo cáo (API) | 67 | 62 | 5 | 93% |
| E. Thu nhập khác, doanh thu Sales (API) | 16 | 12 | 4 | 75% |
| F. Bộ test KIOSK sẵn có của nhóm (`test/kiosk_attendance_api_test.py`) | 35 | 35 | 0 | 100% |
| G. Giao diện (trình duyệt, desktop + mobile 375px) | 16 | 11 | 5 | 69% |
| H. Unit test backend (`mvnw test`) | 34 | 34 | 0 | 100% |
| **Tổng** | **434** | **379** | **55** | **87%** |

Ghi chú: “Lỗi” gồm cả lỗi thật (bug) và chỗ còn thiếu kiểm tra so với nghiệp vụ thực tế; mức độ từng lỗi xem Mục 3. Ca kiểm thử “kỳ vọng nâng cao” (ví dụ giới hạn hợp đồng theo BLLĐ) được đánh dấu rõ là cải thiện, không phải lỗi chặn demo.

### 1.1. Mức độ hoàn thành ước tính

| Module | Hoàn thành | Nhận xét ngắn |
|---|---:|---|
| Xác thực JWT, khóa tạm, đổi/đặt lại mật khẩu, thu hồi token | 90% | Chạy tốt; backend chưa ép đổi mật khẩu tạm |
| Phân quyền RBAC + grant payroll (VIEW/PREPARE/APPROVE/LOCK) | 90% | Tách quyền chặt; còn lộ danh sách kỳ lương cho mọi người |
| Quản trị tài khoản, đề nghị cấp TK, tuyến duyệt, vắng mặt | 88% | Thiếu chặn grant trùng/SoD khi cấp |
| Hồ sơ nhân viên + onboarding + kích hoạt | 80% | Luồng đúng; kiểm tra dữ liệu đầu vào yếu |
| Hợp đồng lao động | 72% | Bỏ qua lương tối thiểu, giới hạn luật, HĐ gia hạn kẹt DRAFT |
| Chấm công tại quầy (QR + ảnh) | 90% | Tốt; chưa kiểm tra file ảnh thật |
| Điều chỉnh công, đánh vắng, bảng công | 83% | Lỗi 500 khi tháng sai; cho tạo trùng |
| Nghỉ phép (PTO) | 78% | NV mới không có quỹ phép, không có tích lũy phép |
| Tăng ca (OT) | 75% | Có thể ghi/đăng ký OT chồng giờ → trả tiền 2 lần |
| Engine tính lương, BH, thuế TNCN | 95% | Tính tay khớp 100%; đúng `payroll_rules.md` |
| Quy trình kỳ lương (chốt công → tính → đối soát → duyệt → khóa → chi trả) | 93% | Chuẩn, có SoD và xung đột lợi ích |
| Phiếu lương PDF, adjustment sau khóa | 93% | Tốt; thiếu giới hạn số tiền adjustment |
| Thu nhập khác, doanh thu Sales | 85% | Thiếu kiểm tra năm, số tiền quá lớn gây 500 |
| Dashboard, báo cáo, CSV, audit log | 88% | Đúng phạm vi quyền |
| Giao diện | 85% | Đẹp, responsive; validate form và vài UX còn thô |
| DevOps, CI, tài liệu, test tự động | 45% | `ci.yml` rỗng, README còn TODO, chưa có integration/E2E |
| **Toàn hệ thống** | **≈ 84%** | Đủ luồng MVP chạy đầu-cuối; cần vá nhóm lỗi P0/P1 trước khi demo |

### 1.2. Điểm mạnh đã xác nhận

- Luồng lương đầu-cuối chạy thật qua API trên kỳ thử 07/2026 (93 NV): chốt công → tính (3,0 s) → Finance đối soát → HR ghi quyết định xung đột → Giám đốc duyệt → Finance khóa → ghi chi trả → job nền sinh 93 phiếu PDF sau ~30 s.
- Tách quyền chặt: người tính không tự đối soát, người lập không tự duyệt, Giám đốc không tự ghi quyết định xung đột lợi ích, Admin không xem được số liệu lương (kể cả trong audit log).
- Khóa kỳ chặn sửa dữ liệu nguồn (công, phép, OT, thu nhập, tham số) bằng cả tầng ứng dụng (`PeriodGuard`) và trigger CSDL.
- Bảo mật API: chống JWT giả (sửa payload, `alg=none`), thu hồi token khi đổi mật khẩu/khóa tài khoản, chống IDOR ở hồ sơ/lương/phiếu lương (trả 404 không lộ bản ghi), KIOSK bị cô lập đúng nhóm API, CORS chặn origin lạ, chống SQL injection (tham số hóa toàn bộ).
- Engine lương: kiểm tra số học trên 93 dòng (Gross − BH − Thuế − Khấu trừ = Net; Net − Tạm ứng + Hoàn chi = Thực chi) không lệch dòng nào; tính tay NV001 và NV009 khớp tuyệt đối.
- Giao diện: React tự escape nên tên nhân viên chứa `<img onerror>` không thực thi; không tràn ngang ở 375px; QR tự đổi sau 15 giây.

---

## 2. Danh sách việc cần sửa trong hôm nay (ưu tiên)

> ✅ **Trạng thái:** toàn bộ mục P0, P1, P2 và Giao diện dưới đây **đã được sửa** ngày 29/11/2026 và xác minh bằng lần chạy lại (352/352 ca API đạt,
> kiểm tra giao diện trên trình duyệt). Bảng giữ nguyên mô tả lỗi ban đầu để đối chiếu.

Mức độ: **P0** = sai tiền/sai dữ liệu/lỗi 500, sửa trước; **P1** = sai nghiệp vụ hoặc thiếu kiểm tra quan trọng; **P2** = bảo mật vận hành, UX, cải thiện.

### P0 — sửa ngay

| # | Lỗi (mã ca) | Ảnh hưởng | Vị trí | Cách sửa đề xuất |
|---|---|---|---|---|
| 1 | **OT bị tính trùng**: ghi OT ngoài lịch trùng hệt khoảng đã ghi vẫn nhận (OT-42); OT ngoài lịch trong giờ hành chính 9h–11h vẫn nhận (OT-43); 2 lịch OT chồng giờ cho cùng NV và NV đăng ký được cả hai (OT-30, OT-36) | Trả tiền OT 2 lần, hoặc trả OT cho giờ đã được trả lương | `overtime/OvertimeService.java:552` (createUnscheduled), `:132` (createSchedule), `:304` (register) | Trong `createUnscheduled` gọi `checkNotOverlappingSchedule` cho từng đoạn; thêm hàm `checkNoOtOverlap(emp, start, end)` kiểm tra giao khoảng với `ot_unscheduled` (PENDING/CONFIRMED) và `ot_registration` (PENDING/APPROVED) rồi gọi ở cả 3 chỗ. Có thể thêm exclusion constraint `tstzrange` ở CSDL |
| 2 | **Nhân viên mới không có quỹ phép** và HR không điều chỉnh được (LEA-B1, LEA-B2): `remainingDays = 0`, `id = null` | NV mới không thể xin phép năm; HR bế tắc vì API điều chỉnh cần `balanceId` | `leave/LeaveService.java:535` (adjustBalance), `:332` (balanceId); `hr/EmployeeService.java` (activate) | Khi kích hoạt NV: tạo `leave_balance` năm hiện tại với `accrued_days` theo tỷ lệ tháng còn lại (12 ngày/năm, BLLĐ Điều 113). Cho phép `POST /leave-balances/adjust` theo `employeeId + year` và tự tạo bản ghi nếu chưa có |
| 3 | **Cho nghỉ việc ngày tương lai chuyển `TERMINATED` ngay** (EMP-42), hợp đồng cũng chấm dứt ngay (EMP-44) | Từ lúc HR nhập đến ngày nghỉ thật, NV không lấy được QR chấm công (`EmployeeQrService` từ chối TERMINATED), không được mời OT, không gửi được đơn phép | `hr/EmployeeService.java:379`, `:382` | Chỉ đổi trạng thái khi `terminationDate <= hôm nay`; còn lại chỉ lưu `termination_date`. Thêm job `@Scheduled` hằng ngày chuyển trạng thái NV/hợp đồng tới hạn (job này cũng xử lý được mục 8 và 24) |
| 4 | **Lỗi 500** ở các đầu vào sai: sai HTTP method (API-01), sai Content-Type (API-02), bảng công/rà soát `month=13` hoặc `0` (ATT-10/11/12), số tiền 10^15 (INC-09) | Người dùng thấy “Đã xảy ra lỗi hệ thống”, log bị ghi lỗi ERROR | `common/exception/GlobalExceptionHandler.java:177`; `attendance/AttendanceService.java:132`, `:162` | Bổ sung handler: `HttpRequestMethodNotSupportedException` → 405, `HttpMediaTypeNotSupportedException` → 415, `DateTimeException` → 422; SQLSTATE `22003`/`22001` → 422. Kiểm tra `1 ≤ month ≤ 12` và `year` hợp lệ trong `review`/`timesheet`. Thêm `@DecimalMax` cho các trường tiền |
| 5 | **Hợp đồng nhận lương dưới tối thiểu vùng** (CON-06: FULL_TIME 1.000.000 đ vẫn 201) dù API lương riêng có chặn (REC-01); **mức đóng BH 500.000 đ** vẫn nhận (REC-05) | Lách quy định lương tối thiểu; BH đóng sai căn cứ | `hr/ContractController.java:171`; `hr/EmployeeRecordsService.java:272` | Gọi `checkMinimumWage` (chuyển sang service dùng chung) trong `create` và `renew` của hợp đồng; với BH, chặn `insuranceSalary` < lương tối thiểu vùng khi tham gia BHXH |
| 6 | **Backend không ép đổi mật khẩu tạm** (AUTH-27): tài khoản vừa được reset vẫn gọi mọi API nghiệp vụ | Mật khẩu tạm do Admin biết vẫn dùng được lâu dài | `security/JwtAuthenticationFilter.java:65` | Khi `must_change_password = true` chỉ cho phép `/auth/me`, `/auth/change-password`, `/auth/logout`; các API khác trả 403 `PASSWORD_CHANGE_REQUIRED` |

### P1 — nên sửa trong hôm nay

| # | Lỗi (mã ca) | Vị trí | Cách sửa đề xuất |
|---|---|---|---|
| 7 | Không kiểm tra định dạng: CCCD `x123` (EMP-26), SĐT `abc-xyz` (EMP-27), SĐT tự sửa `<script>` (EMP-38), MST `abc` (REC-08), quan hệ người phụ thuộc `XYZ` (REC-10) | `hr/EmployeeService.java:226`, `:205`; `hr/EmployeeRecordsService.java:306`, `:252` | Regex: CCCD `^\d{12}$`, SĐT `^0\d{9}$`, MST `^\d{10}(-\d{3})?$`; quan hệ thuộc tập `CHILD/SPOUSE/PARENT/OTHER`. Thêm cả ở frontend |
| 8 | Chức danh không thuộc phòng ban vẫn nhận (EMP-28, ví dụ Giám đốc vào Content); ngày vào làm năm 2099 (EMP-29); tạo NV vào phòng ban đã ngừng (DEP-05); email công việc trùng khác hoa/thường (EMP-45) | `hr/EmployeeService.java:226` | Kiểm tra `job_title.department_id = departmentId`, `department.active`, `hireDate ≤ hôm nay + 6 tháng`; chuẩn hóa `lower(work_email)` + unique index trên `lower(work_email)` |
| 9 | Hợp đồng: xác định thời hạn 60 tháng (CON-07), thử việc 7 tháng (CON-08), ngày ký sau ngày bắt đầu (CON-09) đều nhận. Rà mã: HĐ gia hạn tạo ở trạng thái DRAFT khi ngày bắt đầu ở tương lai nhưng **không có cơ chế tự chuyển ACTIVE** (chỉ có ACTIVE → EXPIRED) | `hr/ContractController.java:171`, `:229`, `:74` | Chặn FIXED_TERM > 36 tháng (BLLĐ Đ.20), PROBATION > 60 ngày (180 ngày với quản lý, Đ.25), `signedDate ≤ startDate`. Trong `expireOverdue` (hoặc job hằng ngày) thêm `UPDATE contract SET status='ACTIVE' WHERE status='DRAFT' AND start_date <= current_date` cho NV đang ACTIVE |
| 10 | Cấp grant payroll trùng hệt vẫn nhận (GRA-04); một tài khoản giữ cả PREPARE và APPROVE (GRA-05); grant cho kỳ không tồn tại trả 409 thay vì 404 (GRA-03) | `auth/AccountService.java:283` | Chặn grant cùng `(account, permission, period)` còn hiệu lực; cảnh báo/chặn kết hợp PREPARE + APPROVE; kiểm tra `period_id` tồn tại |
| 11 | Danh sách/chi tiết kỳ lương mở cho mọi tài khoản, kể cả Employee và Admin (PAY-01, PAY-02): lộ trạng thái, số dòng lương, người tính/duyệt, số chứng từ chi `UNC-VCB-…` | `payroll/PayrollService.java:211` (listPeriods, getPeriod) | `access.requireAny(null, "VIEW","PREPARE","APPROVE","LOCK")`; Employee chỉ dùng `/payslips/me` |
| 12 | Ghi nhận chi trả với ngày chi 01/01/2030 (PAY-31); tạo kỳ 06/2026 sau khi 08–10/2026 đã khóa (PAY-34); adjustment truy thu −999.999.999 đ (PADJ-05) | `payroll/PayrollService.java:763`, `:227`, `:1098` | `paidDate ≤ hôm nay` và `≥ ngày khóa`; chặn/cảnh báo tạo kỳ cũ hơn kỳ đã khóa; giới hạn `|amount|` (ví dụ ≤ 5 lần lương tháng) hoặc yêu cầu xác nhận thêm |
| 13 | Điều chỉnh công: tạo nhiều đơn PENDING cho cùng một ngày (ADJ-08); HR đánh vắng vào Chủ nhật (ATT-18) | `attendance/AttendanceService.java:234`, `:354` | Chặn khi đã có đơn PENDING cùng `employee + work_date`; chặn đánh vắng ngày `scheduledMinutes = 0` |
| 14 | Máy quầy nhận dữ liệu không phải ảnh (file EXE đổi tên thành `image/jpeg`) (KIO-20) | `attendance/KioskService.java:267` | Kiểm tra magic bytes: JPEG `FF D8 FF`, PNG `89 50 4E 47`; có thể đọc bằng `ImageIO` để chắc là ảnh |
| 15 | Nghỉ phép: HR điều chỉnh −100 ngày làm số dư âm (LEA-47); NV xin phép năm hồi tố cho ngày đã có chấm công đủ (LEA-44); đơn nghỉ 01/01/2027 tính 1 ngày vì chưa nhập lịch lễ 2027 (LEA-22) | `leave/LeaveService.java:535`, `doSubmit` | Chặn điều chỉnh làm số dư < 0 (hoặc bắt buộc lý do đặc biệt); cảnh báo khi ngày nghỉ đã có bản ghi công hợp lệ; nhắc HR nhập lịch lễ năm sau (dashboard) |
| 16 | Thu nhập khác: năm 1900 vẫn nhận (INC-08); HR tự tạo khoản thưởng 50 triệu cho chính mình (INC-10, chỉ bị chặn ở bước xác nhận); NV không tồn tại trả 409 thay vì 404 (INC-07) | `income/IncomeController.java:135` | Giới hạn năm (ví dụ năm hiện tại ± 1); chặn người tạo là người hưởng; kiểm tra `employee` tồn tại trước khi insert |
| 17 | Thông báo: hủy lịch OT không báo NV (OT-52); đăng ký OT chỉ báo người duyệt chính, bỏ qua người dự phòng khi người chính vắng (khác với đơn phép đã sửa BUG-11); đơn phép không có người duyệt chỉ ghi audit, không ai được báo | `overtime/OvertimeService.java:253`, `:345`; `leave/LeaveService.java:190` | Gửi `OT_CANCELLED` cho NV đã đăng ký; dùng lại `notifyAssignedApprover` cho OT; báo HR khi đơn không có người duyệt |

### P2 — bảo mật vận hành, UX, kỹ thuật

| # | Vấn đề (mã ca) | Đề xuất |
|---|---|---|
| 18 | Swagger UI và `/v3/api-docs` mở công khai không cần đăng nhập (SEC-01) — `security/SecurityConfig.java:52` | Chỉ bật ở profile `dev` (`springdoc.api-docs.enabled=false` ở prod) |
| 19 | nginx thiếu `X-Frame-Options`, `Content-Security-Policy`, `X-Content-Type-Options`, lộ `Server: nginx/1.31.10` (SEC-04, SEC-05) | Thêm header trong `frontend/nginx.conf`, `server_tokens off;` |
| 20 | JWT lưu ở `localStorage` + chưa có CSP → nếu dính XSS sẽ mất token; `/auth/refresh` không xoay vòng (token cũ vẫn dùng được, AUTH-17); logout một máy đăng xuất mọi máy (AUTH-19) | Thêm CSP; cân nhắc cookie HttpOnly; ghi chú hành vi logout trong tài liệu |
| 21 | Ai biết email cũng khóa được tài khoản người khác 15 phút bằng 5 lần nhập sai (thiết kế khóa theo tài khoản) | Thêm giới hạn theo IP hoặc CAPTCHA sau 3 lần sai |
| 22 | `npm audit`: 4 lỗ hổng (1 critical ở `jspdf ≤ 4.2.0` qua `dompurify`, `react-router` moderate) | Nâng `jspdf` lên 4.2.1+, `react-router-dom` bản vá; kiểm tra lại xuất PDF |
| 23 | Bundle chính 672 KB (cảnh báo > 500 KB) | `React.lazy` theo route, tách `jspdf`/`html2canvas` |
| 24 | Rà mã: điều chuyển (assignment) có ngày hiệu lực tương lai **không bao giờ được áp vào bảng `employee`** vì không có job nền — `hr/EmployeeRecordsService.java:206` | Áp vào job hằng ngày ở mục 3 |
| 25 | `GET /attendance` lấy `LIMIT 1000` rồi mới lọc `status` trong Java → khi dữ liệu lớn sẽ thiếu bản ghi — `attendance/AttendanceService.java:121`; `/attendance/review` truy vấn N+1 theo từng NV (hiện 0,3–1 s, sẽ chậm khi 500 NV) | Đưa điều kiện status vào SQL, thêm phân trang; gom truy vấn |
| 26 | `GET /contracts` có ghi dữ liệu (`expireOverdue` UPDATE trong request đọc); dashboard “HĐ hết hạn ≤ 30 ngày” đếm cả HĐ đã quá hạn nhưng chưa chuyển EXPIRED | Chuyển vào job hằng ngày; đếm `end_date BETWEEN current_date AND current_date + 30` |
| 27 | Chấm công tại quầy vào Chủ nhật được ghi “Hợp lệ” 0 giờ công chuẩn, không gắn với OT (quan sát trên giao diện ngày 29/11) | Đánh dấu NEEDS_REVIEW và gợi ý tạo OT ngoài lịch |
| 28 | CI: `.github/workflows/ci.yml` là file rỗng; README còn nhiều `TODO`; chỉ 34 unit test, chưa có integration test phân quyền và E2E như README cam kết | Viết workflow `mvnw test` + `npm run build`; điền README; đưa các kịch bản API trong báo cáo này thành integration test |

### Giao diện (G)

| Mã | Kiểm tra | Kết quả lần 1 | Ghi chú lần 1 (sau sửa: tất cả ✅) |
|---|---|---|---|
| FE-01 | Bấm Đăng nhập khi để trống | ❌ | Gửi thẳng lên server, hiện lỗi tiếng Anh thô “password: must not be blank; email: must not be blank”. Cần validate phía client + thông điệp tiếng Việt |
| FE-02 | Sai mật khẩu | ✅ | “Email hoặc mật khẩu không đúng” |
| FE-03 | Đăng nhập HR → Tổng quan | ✅ | Hiện số liệu đúng phạm vi HR |
| FE-04 | Danh sách nhân viên, bộ lọc phòng ban/trạng thái | ✅ | |
| FE-05 | Tên NV chứa `<img src=x onerror=alert(1)>` | ✅ | Hiển thị dạng chữ, không thực thi |
| FE-06 | Trang chi tiết NV onboarding hiện danh sách hồ sơ còn thiếu | ✅ | Nút “Kích hoạt” bị khóa đúng |
| FE-07 | Gửi form tạo NV trống | ❌ | Chỉ báo một lỗi “Phải chọn vùng lương…”, không đánh dấu từng trường bắt buộc |
| FE-08 | Dropdown chức danh lọc theo phòng ban | ❌ | Hiện cả 15 chức danh (khớp lỗi backend EMP-28) |
| FE-09 | Chọn quản lý trực tiếp | ❌ | Dropdown 120+ dòng, không có ô tìm kiếm |
| FE-10 | Employee mở `/payroll`, `/accounts` | ✅ | Chặn đúng, nhưng tự chuyển về Tổng quan không báo lý do (nên có trang 403) |
| FE-11 | Mở QR cá nhân | ✅ | QR hiện, đếm ngược 15 s, tự cấp mã mới |
| FE-12 | Trang chấm công: bảng công tháng, lịch sử, xem ảnh | ✅ | |
| FE-13 | Phiếu lương cá nhân: danh sách 4 kỳ, Xem/Tải về | ✅ | |
| FE-14 | Trang chi tiết kỳ lương 07 (HR) | ✅ | Đúng trạng thái, người thực hiện, số liệu |
| FE-15 | Mobile 375px (phiếu lương, nghỉ phép) | ✅ | Không tràn ngang; bảng cuộn trong khung (nút Xem/Tải về bị khuất phải cuộn ngang) |
| FE-16 | `npm run build`, `npm audit` | ❌ | Build OK (52 s) nhưng 4 lỗ hổng thư viện, bundle 672 KB |

---

## 3. Hạn chế và điểm cần cải thiện để sát thực tế hơn

**Nghiệp vụ nhân sự – phép**
- Chưa có tích lũy phép năm tự động (12 ngày/năm theo tháng làm việc, +1 ngày mỗi 5 năm thâm niên – BLLĐ Đ.113, Đ.114), chưa có chuyển phép tồn sang năm sau và hạn sử dụng phép tồn.
- Nửa ngày quy đổi theo phút lịch (sáng 0,4375, chiều 0,5625 ngày). Đúng `payroll_rules.md` nhưng khác thói quen doanh nghiệp (0,5 ngày); nên cho cấu hình.
- Lịch nghỉ lễ phải nhập tay từng năm; chưa có nhắc nhập lịch lễ năm sau, chưa có nghỉ bù tự động khi lễ trùng cuối tuần.
- Không có luồng “quên mật khẩu” tự phục vụ; mọi lần quên phải nhờ Admin.

**Chấm công**
- `work_date` lấy theo ngày quét, nên chưa hỗ trợ ca đêm/qua nửa đêm (check-out sau 0h thành check-in ngày mới).
- Chỉ một máy quầy, không có giới hạn IP/vị trí; chống “chấm hộ” dựa vào ảnh, chưa có so khớp khuôn mặt hay người duyệt ảnh ngẫu nhiên.
- Chưa có phương án offline khi mất mạng ở quầy.

**Lương – thuế – bảo hiểm**
- Engine chỉ tính phần người lao động đóng; phần doanh nghiệp đóng (BHXH 17,5%, BHYT 3%, BHTN 1%, KPCĐ 2%) chưa tính, nên báo cáo quỹ lương chưa phản ánh tổng chi phí nhân sự.
- Chưa có xuất file chi lương cho ngân hàng, báo cáo tăng/giảm lao động BHXH (mẫu D02-TS), tờ khai thuế 05/KK, quyết toán thuế TNCN cuối năm, chứng từ khấu trừ thuế.
- Xuất báo cáo chỉ có CSV; người dùng nghiệp vụ thường cần Excel có định dạng.
- Chưa có import nhân sự/hồ sơ hàng loạt từ Excel (đầu kỳ triển khai rất cần).

**Bảo mật – vận hành**
- Chưa có 2FA cho Admin và người giữ grant lương.
- Chưa có tài liệu backup/restore, giám sát log, cảnh báo job nền lỗi (bảng `job_run_log` có nhưng chưa có cảnh báo).
- Email thông báo mới có profile `mailpit` cho dev; chưa kiểm thử gửi email thật trong lần này.

---

## 4. Phương pháp và dữ liệu kiểm thử

1. Rà soát mã nguồn toàn bộ backend (≈10.200 dòng Java: security, 13 controller, các service nghiệp vụ, engine lương, exception handler, migration) và cấu trúc frontend.
2. Kiểm thử API bằng 6 kịch bản Python (≈350 ca) gọi trực tiếp backend `http://localhost:8001/api/v1`, đăng nhập bằng 7 vai trò: Admin, HR (nv004), Giám đốc (nv001), Finance (nv003), Lead (nv008), Employee (nv009, nv010, nv011, nv020), KIOSK. Mỗi nhóm thử ca đúng, ca biên, ca sai quyền, ca sai dữ liệu, ca tấn công (SQL injection, JWT giả, IDOR, XSS).
3. Chạy lại bộ test KIOSK sẵn có của nhóm (35/35 đạt) để kiểm hồi quy.
4. Luồng lương đầu-cuối: kỳ 11/2026 chưa kết thúc nên không chốt được (backend chặn đúng “Kỳ chưa kết thúc”). Để kiểm thử trọn luồng, tạo kỳ thử 07/2026 và sinh 2.139 bản ghi công đủ ngày bằng SQL cho NV đang làm việc; sau đó toàn bộ thao tác kỳ lương đi qua API thật bằng đúng tài khoản có grant.
5. Giao diện: dùng trình duyệt tích hợp, desktop 800px và mobile 375px, vai trò HR và Employee; theo dõi console và network.
6. Unit test backend `./mvnw -o test` (34/34), `npm audit`, `vite build`.
7. Sao lưu CSDL trước khi test, khôi phục sau khi test; đã kiểm tra lại backend healthy và đăng nhập được.

Giới hạn: không kiểm thử camera thật ở máy quầy (đã có báo cáo 28/11), không kiểm thử email thật, không kiểm thử tải 500 NV đồng thời.

---

## 5. Phần chủ động bỏ qua — ghi chú chi tiết để làm tiếp

Các mục dưới đây là **báo cáo/nghĩa vụ kế toán – bảo hiểm – thuế** mở rộng, không ảnh hưởng tính đúng của lương thực nhận hiện tại.
Hệ thống đã có phần lớn dữ liệu nguồn; mỗi mục ghi rõ hiện trạng, dữ liệu còn thiếu, cách làm đề xuất và ước lượng công.
Biểu mẫu nhà nước thay đổi theo thời gian: HR/kế toán phải đối chiếu văn bản hiện hành trước khi dùng số liệu nộp cơ quan nhà nước.

### 5.1. Phần BHXH, BHYT, BHTN, KPCĐ doanh nghiệp đóng

| Nội dung | Chi tiết |
|---|---|
| Hiện trạng | `PayrollEngine` chỉ tính phần người lao động (BHXH 8%, BHYT 1,5%, BHTN 1%) để trừ vào lương. Phần doanh nghiệp đóng **chưa tính**, nên báo cáo quỹ lương chỉ có Gross/Net, chưa có *tổng chi phí nhân sự*. Lương thực nhận **không bị ảnh hưởng**. |
| Tỷ lệ tham khảo (cần xác nhận theo luật hiện hành) | BHXH 17,5% (hưu trí–tử tuất 14%, ốm đau–thai sản 3%, TNLĐ–BNN 0,5%), BHYT 3%, BHTN 1%, kinh phí công đoàn 2% — tổng ≈ 23,5%. Căn cứ đóng và trần giống phần người lao động (BHXH/BHYT trần 20 lần lương cơ sở, BHTN trần 20 lần lương tối thiểu vùng). |
| Dữ liệu đã có | Hồ sơ bảo hiểm từng nhân viên (`insurance_profile`: tham gia quỹ nào, mức đóng), tham số theo ngày hiệu lực (`payroll_parameter`), trần đóng. |
| Cần bổ sung | 4 tham số mới `EMPLOYER_BHXH_RATE`, `EMPLOYER_BHYT_RATE`, `EMPLOYER_BHTN_RATE`, `UNION_FEE_RATE` (migration, có ngày hiệu lực và nguồn); cột `employer_bhxh`, `employer_bhyt`, `employer_bhtn`, `union_fee`, `employer_total` trong `payroll_line`. |
| Cách làm | Trong engine tính trên **cùng căn cứ đã áp trần** như phần người lao động, làm tròn từng quỹ; **không** cộng vào Gross/Net; lưu vào dòng lương và snapshot. Hiển thị ở chi tiết dòng lương, chi tiết kỳ và báo cáo quỹ lương (cột “Chi phí DN đóng”, “Tổng chi phí nhân sự = Gross + phần DN đóng”). Thêm unit test và cập nhật `payroll_rules.md`. |
| Lưu ý | Kỳ đã khóa không tính lại (dữ liệu bất biến); chỉ áp từ kỳ mới. Tháng nghỉ không lương ≥ 14 ngày không đóng BHXH (engine đã có cảnh báo, dùng chung điều kiện). |
| Ước lượng | 0,5–1 ngày công. |

### 5.2. File chi lương gửi ngân hàng

| Nội dung | Chi tiết |
|---|---|
| Hiện trạng | Có xuất CSV bảng lương nội bộ (`/payroll/periods/{id}/export`) và ghi nhận chi trả (số chứng từ). Chưa có file theo mẫu ngân hàng để chuyển lương hàng loạt. |
| Dữ liệu đã có | Số tài khoản, ngân hàng trên hồ sơ nhân viên (đã có kiểm tra định dạng); số tiền thực chi (`payable`) trên dòng lương. |
| Cần bổ sung | Tài khoản nguồn của công ty và mã chi nhánh (cấu hình); tên chủ tài khoản không dấu; bảng mã ngân hàng (BIN/mã NAPAS) để chuyển liên ngân hàng. |
| Cách làm | API `GET /payroll/periods/{id}/bank-file?format=VCB|TCB|generic` chỉ cho kỳ **LOCKED** và người có grant `LOCK`; cột: STT, họ tên không dấu, số TK, mã ngân hàng, số tiền, nội dung “LUONG T11-2026 NV009”. Kiểm tra trước: nhân viên thiếu/sai số TK, thực chi ≤ 0 thì liệt kê để xử lý thay vì bỏ qua âm thầm. Ghi audit khi xuất; không ghi số TK vào log. Xuất Excel/CSV theo mẫu từng ngân hàng (mỗi ngân hàng một bộ cột). |
| Ước lượng | 0,5 ngày cho mẫu chung + 2–3 giờ cho mỗi mẫu ngân hàng cụ thể. |

### 5.3. Mẫu D02-TS (báo cáo tình hình sử dụng lao động tham gia BHXH, BHYT, BHTN)

| Nội dung | Chi tiết |
|---|---|
| Hiện trạng | Có hồ sơ bảo hiểm theo thời gian hiệu lực và lịch sử thay đổi, nhưng chưa có báo cáo tăng/giảm lao động theo mẫu cơ quan BHXH. |
| Dữ liệu đã có | Ngày vào làm/nghỉ việc, hợp đồng, mức đóng và lịch sử thay đổi mức đóng, tham gia từng quỹ, nghỉ không lương ≥ 14 ngày. |
| Cần bổ sung | **Mã số BHXH** của nhân viên, nơi đăng ký khám chữa bệnh ban đầu, mã phương án tăng/giảm (vd. TM – tăng mới, GH – giảm hẳn, DC – điều chỉnh mức đóng, KL – nghỉ không lương, TS – thai sản…), mã đơn vị BHXH của công ty. Cần migration thêm cột vào `employee`/`insurance_profile`. |
| Cách làm | Báo cáo theo tháng: so sánh trạng thái tham gia đầu kỳ – cuối kỳ để sinh danh sách tăng, giảm, điều chỉnh kèm mã phương án; xuất Excel theo mẫu, HR kiểm tra rồi nhập vào phần mềm kê khai BHXH điện tử. Chỉ HR xem/xuất, có audit. |
| Ước lượng | 1–2 ngày công (phần lớn là bổ sung dữ liệu và ánh xạ mã phương án). |

### 5.4. Tờ khai khấu trừ thuế TNCN 05/KK-TNCN (tháng/quý)

| Nội dung | Chi tiết |
|---|---|
| Hiện trạng | Mỗi dòng lương đã lưu thu nhập chịu thuế, giảm trừ, thu nhập tính thuế, thuế đã khấu trừ, phương pháp và tình trạng cư trú. Chưa có bảng tổng hợp theo tờ khai. |
| Chỉ tiêu cần tổng hợp | Tổng số người lao động / số cá nhân có thu nhập; tổng thu nhập chịu thuế trả cho cá nhân (tách cư trú có HĐ ≥ 3 tháng, cư trú không HĐ hoặc HĐ < 3 tháng, không cư trú); số cá nhân bị khấu trừ; tổng thuế đã khấu trừ theo từng nhóm. |
| Cách làm | Báo cáo `GET /reports/pit-withholding?year=&month=` (hoặc theo quý) gộp từ `payroll_line` của các kỳ **LOCKED** có ngày chi trả thuộc kỳ khai (thuế tính theo thời điểm trả). Xuất Excel có đủ chỉ tiêu để kế toán nhập vào HTKK/eTax; giai đoạn 2 mới xuất XML đúng định dạng HTKK. Quyền: grant `VIEW`. |
| Lưu ý | Cần thêm cờ “HĐ từ 3 tháng trở lên” lấy từ hợp đồng còn hiệu lực tại kỳ để phân nhóm; khoản adjustment ở kỳ sau phải tính vào kỳ chi trả thực tế. |
| Ước lượng | 1 ngày công (bản Excel). |

### 5.5. Quyết toán thuế TNCN năm (05/QTT-TNCN và các bảng kê kèm theo)

| Nội dung | Chi tiết |
|---|---|
| Hiện trạng | Chưa có. Dữ liệu từng tháng đã đủ để tổng hợp năm. |
| Cách tính | Với từng người ủy quyền quyết toán: tổng thu nhập chịu thuế cả năm − BH bắt buộc cả năm − giảm trừ bản thân 12 tháng − giảm trừ người phụ thuộc theo **số tháng** thực tế từng người phụ thuộc → áp biểu lũy tiến theo năm → so với tổng thuế đã khấu trừ trong năm → số nộp thêm / hoàn trả. Người không cư trú, phương pháp 10%, người nghỉ giữa năm xử lý riêng. |
| Cần bổ sung | Danh sách nhân viên **ủy quyền quyết toán** theo năm (cờ + ngày nhận giấy ủy quyền); số tháng giảm trừ người phụ thuộc theo năm (đã có `valid_from/valid_to`, cần hàm tính tháng); biểu thuế năm (nhân 12 từ biểu tháng hoặc tham số riêng). |
| Cách làm | Màn hình “Quyết toán TNCN năm” cho HR/Finance: chọn năm → tính → bảng kê từng người (thu nhập, giảm trừ, thuế phải nộp, đã khấu trừ, chênh lệch) → khóa kết quả → xuất Excel theo các bảng kê; số chênh lệch hoàn/thu chuyển thành **adjustment** vào kỳ lương kế tiếp (đã có cơ chế adjustment có duyệt). |
| Ước lượng | 2–3 ngày công. |

### 5.6. Thứ tự đề xuất nếu làm tiếp

1. 5.1 Phần doanh nghiệp đóng (nhỏ, giúp báo cáo chi phí nhân sự đầy đủ).
2. 5.2 File chi lương ngân hàng (dùng hằng tháng).
3. 5.4 Tờ khai 05/KK (hằng tháng/quý).
4. 5.3 D02-TS (cần bổ sung dữ liệu BHXH trước).
5. 5.5 Quyết toán năm (làm trước kỳ quyết toán đầu năm sau).

## 6. Phụ lục — chi tiết từng ca kiểm thử API (trước và sau khi sửa)

Cột **Lần 1** là kết quả kiểm thử sáng 29/11 (trước khi sửa); cột **Lần 2** là lần chạy lại `test/regression/run_all.py`
chiều 29/11 sau khi sửa (350/350 đạt). “—” là ca chưa có ở lần đó (ca mới bổ sung hoặc đổi kịch bản). Ghi chú là dữ liệu thực tế của lần 1 khi lỗi.

### A. Xác thực, phiên đăng nhập, bảo mật chung — Lần 1: 45/51 · Lần 2: 51/51

| Mã | Nội dung kiểm tra | Lần 1 | Lần 2 | Ghi chú lần 1 |
|---|---|---|---|---|
| AUTH-01 | Đăng nhập đúng admin@hnqmedia.example | ✅ | ✅ |  |
| AUTH-01 | Đăng nhập đúng nv004@hnqmedia.example | ✅ | ✅ |  |
| AUTH-01 | Đăng nhập đúng nv001@hnqmedia.example | ✅ | ✅ |  |
| AUTH-01 | Đăng nhập đúng nv003@hnqmedia.example | ✅ | ✅ |  |
| AUTH-01 | Đăng nhập đúng nv008@hnqmedia.example | ✅ | ✅ |  |
| AUTH-01 | Đăng nhập đúng nv009@hnqmedia.example | ✅ | ✅ |  |
| AUTH-01 | Đăng nhập đúng kiosk.letan@hnqmedia.example | ✅ | ✅ |  |
| AUTH-02 | Email không phân biệt hoa thường | ✅ | ✅ |  |
| AUTH-03 | Sai mật khẩu -> 401 INVALID_CREDENTIALS | ✅ | ✅ |  |
| AUTH-04 | Email không tồn tại -> cùng thông báo (không lộ tài khoản) | ✅ | ✅ |  |
| AUTH-05 | Thiếu email/mật khẩu -> 422 | ✅ | ✅ |  |
| AUTH-06 | Email sai định dạng -> 422 | ✅ | ✅ |  |
| AUTH-07 | SQL injection ở email -> không đăng nhập được | ✅ | ✅ |  |
| AUTH-08 | JSON hỏng -> 422 | ✅ | ✅ |  |
| AUTH-09 | Sai 5 lần -> ACCOUNT_TEMP_LOCKED | ✅ | ✅ |  |
| AUTH-10 | Đang khóa tạm: mật khẩu đúng vẫn bị chặn, có số phút còn lại | ✅ | ✅ |  |
| AUTH-11 | Không token -> 401 | ✅ | ✅ |  |
| AUTH-12 | Token hỏng -> 401 | ✅ | ✅ |  |
| AUTH-13 | Sửa payload JWT (đổi sub) -> 401 | ✅ | ✅ |  |
| AUTH-14 | JWT alg=none -> 401 | ✅ | ✅ |  |
| AUTH-15 | /auth/me trả grants, teamSize, approver | ✅ | ✅ |  |
| AUTH-16 | Refresh token -> token mới | ✅ | ✅ |  |
| AUTH-17 | Token cũ vẫn dùng được sau refresh (không xoay vòng) | ✅ | ✅ |  |
| AUTH-18 | Logout thu hồi token | ✅ | ✅ |  |
| AUTH-19 | Logout 1 thiết bị thu hồi luôn mọi phiên khác (token_version) | ✅ | ✅ |  |
| AUTH-20 | Đổi MK: sai MK hiện tại -> 422 | ✅ | ✅ |  |
| AUTH-21 | Đổi MK: không đạt chính sách -> 422 PASSWORD_POLICY | ✅ | ✅ |  |
| AUTH-22 | Đổi MK thành công trả token mới | ✅ | ✅ |  |
| AUTH-23 | Token cũ bị thu hồi sau đổi MK | ✅ | ✅ |  |
| AUTH-24 | Đổi MK trùng MK cũ -> PASSWORD_REUSED | ✅ | ✅ |  |
| AUTH-25 | Admin reset MK trả MK tạm đạt chính sách | ✅ | ✅ |  |
| AUTH-26 | Đăng nhập MK tạm -> mustChangePassword=true | ✅ | ✅ |  |
| AUTH-27 | Backend chặn gọi API nghiệp vụ khi chưa đổi MK tạm | ❌ | ✅ | status=200 (backend KHÔNG ép đổi mật khẩu) |
| AUTH-28 | KIOSK gọi /employees -> 403 | ✅ | ✅ |  |
| AUTH-28 | KIOSK gọi /attendance/today -> 403 | ✅ | ✅ |  |
| AUTH-28 | KIOSK gọi /payroll/periods -> 403 | ✅ | ✅ |  |
| AUTH-28 | KIOSK gọi /accounts -> 403 | ✅ | ✅ |  |
| AUTH-28 | KIOSK gọi /notifications -> 403 | ✅ | ✅ |  |
| AUTH-29 | HR gọi /kiosk/me -> 403 | ✅ | ✅ |  |
| API-01 | Sai method (DELETE /employees) -> 405 | ❌ | ✅ | (500, {'code': 'INTERNAL_ERROR', 'message': 'Đã xảy ra lỗi hệ thống', 'timestamp': '2026-11-29T02:31:29.904600502Z'}) |
| API-02 | Sai Content-Type -> 415 | ❌ | ✅ | (500, {'code': 'INTERNAL_ERROR', 'message': 'Đã xảy ra lỗi hệ thống', 'timestamp': '2026-11-29T02:31:29.923033561Z'}) |
| API-03 | Đường dẫn không tồn tại -> 404 | ✅ | ✅ |  |
| API-04 | Path id sai kiểu -> 422 | ✅ | ✅ |  |
| API-05 | page âm/size cực lớn được kiểm soát | ✅ | ✅ |  |
| API-06 | GET /health public | ✅ | ✅ |  |
| SEC-01 | Swagger/OpenAPI không mở công khai | ❌ | ✅ | status=200 (tài liệu API lộ công khai) |
| SEC-02 | /actuator/env không lộ | ✅ | ✅ |  |
| SEC-03 | CORS chặn origin lạ | ✅ | ✅ |  |
| SEC-04 | Frontend có header X-Frame-Options/CSP | ❌ | ✅ | ['server', 'date', 'content-type', 'content-length', 'last-modified', 'connection', 'etag', 'accept-ranges'] |
| SEC-05 | Frontend không lộ phiên bản nginx | ❌ | ✅ | nginx/1.31.10 |
| FE-00 | SPA deep-link (F5 tại /employees/123) trả index.html | ✅ | ✅ |  |

### B. Nhân sự, hợp đồng, hồ sơ, tài khoản, phòng ban — Lần 1: 102/123 · Lần 2: 125/125

| Mã | Nội dung kiểm tra | Lần 1 | Lần 2 | Ghi chú lần 1 |
|---|---|---|---|---|
| EMP-01 | HR xem toàn bộ nhân viên | ✅ | ✅ |  |
| EMP-02 | Employee xem danh sách nhân sự -> 403 | ✅ | ✅ |  |
| EMP-03 | Manager (Lead) chỉ thấy team | ✅ | ✅ |  |
| EMP-04 | Admin chỉ thấy định danh tối thiểu (ẩn phone/manager) | ✅ | ✅ |  |
| EMP-05 | Tìm kiếm theo mã | ✅ | ✅ |  |
| EMP-06 | Tìm kiếm chuỗi SQL injection không lỗi | ✅ | ✅ |  |
| EMP-07 | Lọc status không hợp lệ -> 422 (hoặc rỗng) | ✅ | ✅ |  |
| EMP-08 | Employee xem hồ sơ người khác -> 404 | ✅ | ✅ |  |
| EMP-09 | Employee xem hồ sơ chính mình FULL | ✅ | ✅ |  |
| EMP-10 | Manager xem nhân viên team BASIC, ẩn CCCD/STK | ✅ | ✅ |  |
| EMP-11 | IDOR: Employee xem salaries của người khác -> 404 | ✅ | ✅ |  |
| EMP-12 | Manager xem salaries (nhạy cảm) của team -> 404 | ✅ | ✅ |  |
| EMP-11 | IDOR: Employee xem allowances của người khác -> 404 | ✅ | ✅ |  |
| EMP-12 | Manager xem allowances (nhạy cảm) của team -> 404 | ✅ | ✅ |  |
| EMP-11 | IDOR: Employee xem dependents của người khác -> 404 | ✅ | ✅ |  |
| EMP-12 | Manager xem dependents (nhạy cảm) của team -> 404 | ✅ | ✅ |  |
| EMP-11 | IDOR: Employee xem insurance-profiles của người khác -> 404 | ✅ | ✅ |  |
| EMP-12 | Manager xem insurance-profiles (nhạy cảm) của team -> 404 | ✅ | ✅ |  |
| EMP-11 | IDOR: Employee xem tax-profiles của người khác -> 404 | ✅ | ✅ |  |
| EMP-12 | Manager xem tax-profiles (nhạy cảm) của team -> 404 | ✅ | ✅ |  |
| EMP-11 | IDOR: Employee xem assignments của người khác -> 404 | ✅ | ✅ |  |
| EMP-12 | Manager xem assignments (nhạy cảm) của team -> 404 | ✅ | ✅ |  |
| EMP-13 | Employee xem lương của chính mình | ✅ | ✅ |  |
| EMP-14 | Nhân viên không tồn tại -> 404 | ✅ | ✅ |  |
| EMP-15 | Employee tạo nhân viên -> 403 | ✅ | ✅ |  |
| EMP-16 | Admin tạo nhân viên -> 403 | ✅ | ✅ |  |
| EMP-17 | Tạo NV: Ngày sinh tương lai -> 422 | ✅ | ✅ |  |
| EMP-18 | Tạo NV: Chưa đủ 18 tuổi -> 422 | ✅ | ✅ |  |
| EMP-19 | Tạo NV: Loại nhân sự sai -> 422 | ✅ | ✅ |  |
| EMP-20 | Tạo NV: Thiếu vùng lương -> 422 | ✅ | ✅ |  |
| EMP-21 | Tạo NV: Phòng ban không tồn tại -> 422 | ✅ | ✅ |  |
| EMP-22 | Tạo NV: Email công việc sai định dạng -> 422 | ✅ | ✅ |  |
| EMP-23 | Tạo NV: Thiếu họ tên -> 422 | ✅ | ✅ |  |
| EMP-24 | Tạo NV: Trùng mã nhân viên NV001 -> 409 | ✅ | ✅ |  |
| EMP-25 | Tạo NV: Trùng email công việc -> 409 | ✅ | ✅ |  |
| EMP-26 | Tạo NV: CCCD sai định dạng (chữ, 3 ký tự) -> 422 | ❌ | ✅ | (201, None, None) |
| EMP-27 | Tạo NV: SĐT sai định dạng -> 422 | ❌ | ✅ | (201, None, None) |
| EMP-28 | Tạo NV: Chức danh không thuộc phòng ban (DIRECTOR vào Content) -> 422 | ❌ | ✅ | (201, None, None) |
| EMP-29 | Tạo NV: Ngày vào làm quá xa tương lai (2099) -> 422 | ❌ | ✅ | (201, None, None) |
| EMP-30 | Tạo NV: Quản lý trực tiếp không tồn tại -> 422 | ✅ | ✅ |  |
| EMP-31 | Họ tên chứa HTML được lưu nguyên văn (FE phải escape) | ✅ | ✅ |  |
| EMP-32 | HR tạo nhân viên hợp lệ -> 201, trạng thái ONBOARDING | ✅ | ✅ |  |
| EMP-33 | Kích hoạt khi thiếu hồ sơ -> 422 ONBOARDING_INCOMPLETE | ✅ | ✅ |  |
| EMP-34 | Onboarding-check liệt kê thiếu HĐ/thuế/BH/tuyến duyệt | ✅ | ✅ |  |
| CON-01 | Tạo HĐ: Loại HĐ sai -> 422 | ✅ | ✅ |  |
| CON-02 | Tạo HĐ: Ngày kết thúc trước ngày bắt đầu -> 422 | ✅ | ✅ |  |
| CON-03 | Tạo HĐ: HĐ xác định thời hạn thiếu ngày kết thúc -> 422 | ✅ | ✅ |  |
| CON-04 | Tạo HĐ: HĐ không thời hạn có ngày kết thúc -> 422 | ✅ | ✅ |  |
| CON-05 | Tạo HĐ: Lương âm -> 422 | ✅ | ✅ |  |
| CON-06 | Tạo HĐ: Lương dưới tối thiểu vùng I (1.000.000) cho FULL_TIME -> 422 | ❌ | ✅ | (201, None, None) |
| CON-07 | Tạo HĐ: HĐ xác định thời hạn > 36 tháng (BLLĐ Điều 20) -> 422 | ❌ | ✅ | (201, None, None) |
| CON-08 | Tạo HĐ: HĐ thử việc > 60 ngày (BLLĐ Điều 25) -> 422 | ❌ | ✅ | (201, None, None) |
| CON-09 | Tạo HĐ: Ngày ký sau ngày bắt đầu -> 422 | ❌ | ✅ | (201, None, None) |
| CON-10 | Tạo HĐ hợp lệ cho NV ONBOARDING -> DRAFT | ✅ | ✅ |  |
| CON-11 | HĐ chồng lấn thời gian -> 409 | ✅ | ✅ |  |
| CON-12 | Trùng số HĐ -> 409 | ✅ | ✅ |  |
| CON-13 | Employee chỉ thấy HĐ của mình | ✅ | ✅ |  |
| CON-14 | Employee xem HĐ người khác -> 404 | ✅ | ✅ |  |
| CON-15 | Admin xem HĐ -> 403 | ✅ | ✅ |  |
| CON-16 | Dữ liệu in HĐ có người đại diện, lương | ✅ | ✅ |  |
| CON-17 | Lọc HĐ sắp hết hạn 30 ngày | ✅ | ✅ |  |
| REC-01 | Lương < tối thiểu vùng qua API salaries -> 422 BELOW_MIN_WAGE | ✅ | ✅ |  |
| REC-02 | Lương hiệu lực trước bản ghi gần nhất -> 409 | ✅ | ✅ |  |
| REC-03 | Employee tự tăng lương -> 403 | ✅ | ✅ |  |
| REC-04 | BH tham gia nhưng mức đóng 0 -> 422 | ✅ | ✅ |  |
| REC-05 | Mức đóng BH < lương tối thiểu vùng -> 422 | ❌ | ✅ | (201, None) |
| REC-06 | Thêm hồ sơ BH hợp lệ | ✅ | ✅ |  |
| REC-07 | Cam kết 08 thiếu hồ sơ -> 422 | ✅ | ✅ |  |
| REC-08 | MST sai định dạng (abc) -> 422 | ❌ | ✅ | (201, None) |
| REC-09 | Người phụ thuộc đã xác minh thiếu giấy tờ -> 422 | ✅ | ✅ |  |
| REC-10 | Quan hệ người phụ thuộc không hợp lệ (XYZ) -> 422 | ❌ | ✅ | (201, None) |
| REC-11 | Thêm phụ cấp ăn trưa | ✅ | ✅ |  |
| REC-12 | Phụ cấp cùng loại chồng lấn -> 409 | ✅ | ✅ |  |
| REC-13 | Tự làm quản lý chính mình -> 422 | ✅ | ✅ |  |
| ROU-01 | Tuyến duyệt tự duyệt -> 422 | ✅ | ✅ |  |
| ROU-02 | Người dự phòng thiếu văn bản chỉ định -> 422 | ✅ | ✅ |  |
| ROU-03 | Cập nhật tuyến duyệt hợp lệ | ✅ | ✅ |  |
| ROU-04 | Employee sửa tuyến duyệt -> 403 | ✅ | ✅ |  |
| EMP-35 | Kích hoạt sau khi đủ hồ sơ -> ACTIVE | ✅ | ✅ |  |
| CON-18 | HĐ DRAFT tự chuyển ACTIVE khi kích hoạt | ✅ | ✅ |  |
| ACC-01 | HR đề nghị role ADMIN cho nhân viên -> 422 | ✅ | ✅ |  |
| ACC-02 | Employee tạo đề nghị cấp TK -> 403 | ✅ | ✅ |  |
| ACC-03 | HR tạo đề nghị cấp TK | ✅ | ✅ |  |
| ACC-04 | Đề nghị trùng -> 409 | ✅ | ✅ |  |
| ACC-05 | HR tự xử lý đề nghị -> 403 | ✅ | ✅ |  |
| ACC-06 | Admin xử lý đề nghị -> tạo TK + MK tạm | ✅ | ✅ |  |
| ACC-07 | Xử lý lại đề nghị đã DONE -> 409 | ✅ | ✅ |  |
| ACC-08 | NV mới đăng nhập bằng MK tạm | ✅ | ✅ |  |
| LEA-B1 | NV mới có quỹ phép năm (tự cấp theo tháng làm việc) | ❌ | ✅ | remainingDays=0 id=None -> NV mới không có quỹ phép, HR không thể điều chỉnh vì chưa có bản ghi leave_balance |
| LEA-B2 | HR có id quỹ phép để điều chỉnh cho NV mới | ❌ | ✅ | None |
| ACC-09 | Role không hợp lệ -> 422 | ✅ | ✅ |  |
| ACC-10 | NV đã có TK -> 409 | ✅ | ✅ |  |
| ACC-11 | KIOSK thiếu điểm chấm công -> 422 | ✅ | ✅ |  |
| ACC-12 | Admin gắn hồ sơ NV -> 422 | ✅ | ✅ |  |
| ACC-13 | MK tạm yếu -> 422 | ✅ | ✅ |  |
| ACC-14 | Admin tự khóa mình -> 422 | ✅ | ✅ |  |
| ACC-15 | Admin tự đổi role -> 403 | ✅ | ✅ |  |
| ACC-16 | Khóa TK -> token hiện tại bị thu hồi ngay | ✅ | ✅ |  |
| ACC-17 | TK bị khóa không đăng nhập được | ✅ | ✅ |  |
| ACC-18 | Mở khóa -> đăng nhập lại được | ✅ | ✅ |  |
| ACC-19 | Khóa TK không tồn tại -> 404 | ✅ | ✅ |  |
| ACC-20 | HR xem danh sách TK -> 403 | ✅ | ✅ |  |
| GRA-01 | Cấp grant lương cho Admin -> 422 | ✅ | ✅ |  |
| GRA-02 | Quyền payroll không hợp lệ -> 422 | ✅ | ✅ |  |
| GRA-03 | Grant cho kỳ lương không tồn tại -> 404/422 | ❌ | ✅ | (409, 'REFERENCE_VIOLATION') |
| GRA-04 | Grant trùng (cùng quyền, đang hiệu lực) bị chặn | ❌ | ✅ | status=201 -> cho phép tạo grant trùng |
| GRA-05 | Một người giữ cả PREPARE và APPROVE bị cảnh báo/chặn (SoD) | ❌ | ✅ | status=201 -> cho phép 1 TK giữ PREPARE+APPROVE (chỉ chặn ở bước duyệt) |
| GRA-06 | Thu hồi grant đã thu hồi -> 409 | ✅ | ✅ |  |
| DEP-01 | Trùng mã phòng ban -> 409 | ✅ | ✅ |  |
| DEP-02 | Employee tạo phòng ban -> 403 | ✅ | ✅ |  |
| DEP-03 | HR tạo phòng ban | ✅ | ✅ |  |
| DEP-04 | Ngừng phòng ban còn nhân sự -> 409 | ✅ | ✅ |  |
| DEP-05 | Tạo NV vào phòng ban đã ngừng hoạt động -> 422 | ❌ | ✅ | status=201 -> cho phép |
| EMP-36 | Sửa với version cũ -> 409 VERSION_CONFLICT | ✅ | ✅ |  |
| EMP-37 | NV tự sửa SĐT | ✅ | ✅ |  |
| EMP-38 | NV tự sửa SĐT không hợp lệ -> 422 | ❌ | ✅ | status=200 -> chấp nhận SĐT "<script>" |
| EMP-39 | Admin (không hồ sơ) sửa /me/profile -> 403 | ✅ | ✅ |  |
| EMP-40 | Nghỉ việc trước ngày vào làm -> 422 | ✅ | ✅ |  |
| EMP-41 | Cho nghỉ việc ngày tương lai | ✅ | ✅ |  |
| EMP-42 | Nghỉ việc tương lai: trạng thái vẫn ACTIVE tới ngày nghỉ | ❌ | ✅ | status=TERMINATED ngay lập tức dù ngày nghỉ 31/12 (lương/chấm công tháng 12 có thể bị loại) |
| EMP-43 | Nghỉ việc tương lai: vẫn đăng nhập được (BUG-13) | ✅ | ✅ |  |
| EMP-44 | Nghỉ việc tương lai: HĐ vẫn hiệu lực đến ngày nghỉ | ❌ | ✅ | HĐ chuyển TERMINATED ngay |
| EMP-45 | Tạo NV trùng email công việc khác hoa/thường (NV001@HNQMEDIA.EXAMPLE) | ❌ | ✅ | 201 – nhận trùng; sau này cấp tài khoản sẽ lỗi 409 vì so sánh lower() |
| ACC-08b | NV dùng MK tạm gọi API nghiệp vụ -> 403 PASSWORD_CHANGE_REQUIRED | — | ✅ | Ca bổ sung ở lần 2 |
| ACC-08c | NV đổi MK tạm thành công | — | ✅ | Ca bổ sung ở lần 2 |

### C. Chấm công, điều chỉnh công, nghỉ phép, OT — Lần 1: 78/92 · Lần 2: 89/89

| Mã | Nội dung kiểm tra | Lần 1 | Lần 2 | Ghi chú lần 1 |
|---|---|---|---|---|
| ATT-10 | Bảng công tháng 13 -> 422 | ❌ | ✅ | (500, 'INTERNAL_ERROR') |
| ATT-11 | Bảng công tháng 0 -> 422 | ❌ | ✅ | (500, 'INTERNAL_ERROR') |
| ATT-12 | Review tháng 13 -> 422 | ❌ | ✅ | (500, 'INTERNAL_ERROR') |
| ATT-13 | Employee xem bảng công người khác -> 404 | ✅ | ✅ |  |
| ATT-14 | Manager xem bảng công team | ✅ | ✅ |  |
| ATT-15 | Admin xem bảng công -> 403 | ✅ | ✅ |  |
| PERF-01 | HR rà soát công tháng (100+ NV) < 3s (thực tế 930 ms) | ✅ | ✅ |  |
| PERF-02 | Danh sách chấm công toàn công ty < 2s (209 ms, 1000 dòng) | ✅ | ✅ |  |
| ATT-16 | Lọc chấm công theo trạng thái | ✅ | ✅ |  |
| KIO-20 | Gửi dữ liệu không phải ảnh (giả JPEG) -> 422 | ❌ | ✅ | status=200 -> chấp nhận file không phải ảnh |
| ADJ-01 | Điều chỉnh công ngày tương lai -> 422 | ✅ | ✅ |  |
| ADJ-02 | Thiếu minh chứng -> 422 EVIDENCE_REQUIRED | ✅ | ✅ |  |
| ADJ-03 | Giờ ra trước giờ vào -> 422 | ✅ | ✅ |  |
| ADJ-04 | Employee tạo điều chỉnh cho người khác -> 422 | ✅ | ✅ |  |
| ADJ-05 | Điều chỉnh công tháng đã khóa (10/2026) -> 409 PERIOD_FROZEN | ✅ | ✅ |  |
| ADJ-06 | Giờ vào khác ngày công -> 422 | ✅ | ✅ |  |
| ADJ-07 | Tạo điều chỉnh công hợp lệ | ✅ | ✅ |  |
| ADJ-08 | Tạo trùng điều chỉnh cùng ngày khi đang PENDING -> 409 | ❌ | ✅ | status=201 -> cho phép nhiều đơn PENDING cùng ngày |
| ADJ-09 | Employee tự duyệt -> 403 | ✅ | ✅ |  |
| ADJ-10 | Employee khác duyệt -> 403 | ✅ | ✅ |  |
| ADJ-11 | Từ chối không lý do -> 422 | ✅ | ✅ |  |
| ADJ-12 | Manager trực tiếp duyệt điều chỉnh | ✅ | ✅ |  |
| ADJ-13 | Duyệt lại đơn đã duyệt -> 409 | ✅ | ✅ |  |
| ADJ-14 | Bản ghi công cập nhật CONFIRMED, có giờ làm | ✅ | ✅ |  |
| ATT-17 | HR đánh vắng ngày NV đã có đơn nghỉ được duyệt -> 409 | ✅ | ✅ |  |
| ATT-18 | Đánh vắng vào Chủ nhật (ngày nghỉ) -> 422 | ❌ | ✅ | status=201 -> cho phép |
| ATT-19 | Admin tạo điểm chấm công -> 403 (chỉ HR) | ✅ | ✅ |  |
| LEA-20 | Preview đơn rơi vào T7-CN -> 0 ngày | ✅ | ✅ |  |
| LEA-21 | Gửi đơn 0 ngày làm việc (T7-CN) -> 422 | ✅ | ✅ |  |
| LEA-22 | Preview đơn nghỉ đúng ngày lễ 01/01/2027 -> 0 ngày | ❌ | ✅ | totalDays=1.0 (chưa nhập lịch lễ 2027?) |
| LEA-23 | Ngày kết thúc trước ngày bắt đầu -> 422 | ✅ | ✅ |  |
| LEA-24 | Khoảng nghỉ > 3 tháng -> 422 | ✅ | ✅ |  |
| LEA-25 | Nghỉ ốm thiếu minh chứng -> 422 EVIDENCE_REQUIRED | ✅ | ✅ |  |
| LEA-26 | Loại nghỉ không tồn tại -> 422 | ✅ | ✅ |  |
| LEA-27 | Vượt số dư phép năm -> 422 INSUFFICIENT_BALANCE | ✅ | ✅ |  |
| LEA-28 | Nghỉ theo giờ: giờ kết thúc trước bắt đầu -> 422 | ✅ | ✅ |  |
| LEA-29 | Đơn vị nghỉ không hợp lệ -> 422 | ✅ | ✅ |  |
| LEA-30 | Gửi đơn phép năm 1 ngày -> PENDING, có người duyệt | ✅ | ✅ |  |
| LEA-31 | Đơn trùng ngày với đơn đang chờ -> 409 LEAVE_OVERLAP | ✅ | ✅ |  |
| LEA-32 | Tự duyệt đơn của mình -> 403 | ✅ | ✅ |  |
| LEA-33 | HR không nằm trên tuyến duyệt -> 403 | ✅ | ✅ |  |
| LEA-34 | Người dự phòng duyệt khi người chính vẫn có mặt -> 403/422 | ✅ | ✅ |  |
| LEA-35 | Đơn xuất hiện trong hộp duyệt của Lead | ✅ | ✅ |  |
| LEA-36 | Lead nhận thông báo đơn chờ duyệt | ✅ | ✅ |  |
| LEA-37 | Từ chối không lý do -> 422 | ✅ | ✅ |  |
| LEA-38 | Lead duyệt đơn | ✅ | ✅ |  |
| LEA-39 | Duyệt xong trừ 1 ngày phép | ✅ | ✅ |  |
| LEA-40 | Hủy trực tiếp đơn đã duyệt -> 409 | ✅ | ✅ |  |
| LEA-41 | Gửi yêu cầu hủy đơn đã duyệt | ✅ | ✅ |  |
| LEA-42 | Duyệt hủy -> hoàn lại phép, đơn gốc CANCELLED | ✅ | ✅ |  |
| LEA-43 | Đơn nghỉ trong tháng đã khóa lương -> 409 | ✅ | ✅ |  |
| LEA-44 | Đơn nghỉ phép năm hồi tố (ngày đã qua, NV đã có chấm công) bị chặn/cảnh báo | ❌ | ✅ | status=201 -> cho phép xin nghỉ hồi tố cho ngày đã đi làm (không đối chiếu chấm công) |
| LEA-45 | NV khác xem đơn nghỉ của NV009 -> 404 | ✅ | ✅ |  |
| LEA-46 | Employee xem quỹ phép toàn công ty -> 403 | ✅ | ✅ |  |
| LEA-47 | Điều chỉnh quỹ phép làm số dư âm (-100) -> 422 | ❌ | ✅ | status=200 -> cho phép số dư âm |
| PERF-03 | HR xem quỹ phép toàn công ty < 2s (364 ms) | ✅ | ✅ |  |
| OT-20 | Lập lịch OT ngày đã qua -> 422 | ✅ | ✅ |  |
| OT-21 | Giờ kết thúc trước bắt đầu -> 422 | ✅ | ✅ |  |
| OT-22 | Không chọn nhân viên -> 422 | ✅ | ✅ |  |
| OT-23 | Manager mời NV ngoài team -> 403 | ✅ | ✅ |  |
| OT-24 | OT trùng giờ làm việc theo lịch (T2 9-11h) -> 422 | ✅ | ✅ |  |
| OT-25 | OT 6 giờ/ngày vượt giới hạn 4h -> 422 OT_LIMIT_DAY | ✅ | ✅ |  |
| OT-26 | Employee lập lịch OT -> 403 | ✅ | ✅ |  |
| OT-27 | Admin lập lịch OT -> 403 | ✅ | ✅ |  |
| OT-28 | Lead lập lịch OT T7 05/12 8-11h | ✅ | ✅ |  |
| OT-29 | Đăng ký lịch chưa công bố -> 409 | ✅ | ✅ |  |
| OT-30 | Lập lịch OT thứ 2 chồng giờ với lịch đã có cho cùng NV -> 422 | ❌ | ✅ | status=201 -> cho phép 2 lịch OT chồng giờ |
| OT-31 | Đăng ký không đồng ý -> 422 CONSENT_REQUIRED | ✅ | ✅ |  |
| OT-32 | NV không được mời đăng ký -> 404 | ✅ | ✅ |  |
| OT-33 | Đăng ký ngoài khung lịch -> 422 | ✅ | ✅ |  |
| OT-34 | Đăng ký OT hợp lệ (180 phút) | ✅ | ✅ |  |
| OT-35 | Đăng ký trùng -> 409 | ✅ | ✅ |  |
| OT-36 | Đăng ký OT chồng giờ với đăng ký khác cùng ngày -> 409/422 | ❌ | ✅ | status=201 -> 2 đăng ký OT chồng giờ (09-10h bị tính 2 lần) |
| OT-37 | Duyệt số phút > đăng ký -> 422 | ✅ | ✅ |  |
| OT-38 | Tự duyệt OT -> 403 | ✅ | ✅ |  |
| OT-39 | Lead duyệt 120/180 phút | ✅ | ✅ |  |
| OT-40 | Xác nhận giờ thực tế trước ngày OT -> 422 | ✅ | ✅ |  |
| OT-41 | Ghi OT ngoài lịch 19h-21h 27/11 | ✅ | ✅ |  |
| OT-42 | Ghi OT ngoài lịch trùng khoảng giờ đã ghi -> 409 | ❌ | ✅ | status=201 -> cho phép ghi trùng (nguy cơ trả OT 2 lần) |
| OT-43 | OT ngoài lịch trùng giờ làm chính thức (9h-11h T6) -> 422 | ❌ | ✅ | Kiểm lại ngày trống OT: 201 – OT ngoài lịch 9h–11h thứ Ba (giờ hành chính) vẫn được ghi |
| OT-44 | OT ngoài lịch ngày tương lai -> 422 | ✅ | ✅ |  |
| OT-45 | OT 23h-01h tách 2 ngày (BUG-14) | ✅ | ✅ |  |
| OT-46 | Tự xác minh OT ngoài lịch -> 403 | ✅ | ✅ |  |
| OT-47 | Từ chối OT ngoài lịch không lý do -> 422 | ✅ | ✅ |  |
| OT-48 | Lead xác minh OT ngoài lịch | ✅ | ✅ |  |
| OT-49 | Employee hủy lịch OT -> 403 | ✅ | ✅ |  |
| OT-50 | Lead hủy lịch (chưa có giờ thực tế) -> đăng ký bị hủy theo | ✅ | ✅ |  |
| OT-51 | Đăng ký của lịch bị hủy chuyển CANCELLED | ✅ | ✅ |  |
| OT-52 | NV nhận thông báo khi lịch OT bị hủy | ❌ | ✅ | ['OT được duyệt', 'Lịch OT mới', 'Lịch OT mới', 'Đơn nghỉ được duyệt', 'Đơn nghỉ được duyệt'] |
| LEA-48 | NV khác sửa đơn nháp của NV011 -> 404 | ✅ | — |  |
| LEA-49 | NV khác gửi đơn nháp của NV011 -> 404 | ✅ | — |  |
| LEA-50 | Nghỉ nửa ngày chiều = 0,5625 ngày (theo phút lịch) | ✅ | — |  |

### D. Kỳ lương, phiếu lương, điều chỉnh, tham số, báo cáo — Lần 1: 62/67 · Lần 2: 71/71

| Mã | Nội dung kiểm tra | Lần 1 | Lần 2 | Ghi chú lần 1 |
|---|---|---|---|---|
| PAY-01 | Employee xem kỳ lương -> 403 | ❌ | ✅ | 200 |
| PAY-02 | Admin xem kỳ lương -> 403 (không có quyền lương) | ❌ | ✅ | 200 |
| PAY-03 | Manager thường xem dòng lương -> 403 | ✅ | ✅ |  |
| PAY-04 | Finance (VIEW) xem dòng lương | ✅ | ✅ |  |
| PAY-05 | Xuất CSV bảng lương (VIEW) | ✅ | ✅ |  |
| PAY-06 | Giám đốc (chỉ APPROVE) xuất CSV -> 403 | ✅ | ✅ |  |
| PAY-07 | Tính lương khi chưa chốt công -> 422 | ✅ | ✅ |  |
| PAY-08 | Giám đốc chốt công -> 403 | ✅ | ✅ |  |
| PAY-09 | HR chốt công kỳ 07 | ✅ | ✅ |  |
| PAY-10 | Sau chốt công: sửa công tháng 07 -> 409 PERIOD_FROZEN | ✅ | ✅ |  |
| PAY-11 | Mở lại chốt công | ✅ | ✅ |  |
| PAY-12 | Tính lương 93 NV (3018 ms) | ✅ | ✅ |  |
| PERF-04 | Tính lương < 10s cho ~100 NV | ✅ | ✅ |  |
| PAY-13 | Mọi dòng lương: Gross−BH−Thuế−Khấu trừ = Net; Net−Tạm ứng+Hoàn chi = Thực chi | ✅ | ✅ |  |
| PAY-14 | Chi tiết dòng lương có items + snapshot | ✅ | ✅ |  |
| PAY-15 | NV xem dòng lương nội bộ qua /payroll/lines -> 403 | ✅ | ✅ |  |
| PAY-16 | Duyệt khi chưa đối soát -> 409 NOT_RECONCILED | ✅ | ✅ |  |
| PAY-17 | HR (người tính) tự đối soát -> 403 SELF_RECONCILE_FORBIDDEN | ✅ | ✅ |  |
| PAY-18 | Finance đối soát | ✅ | ✅ |  |
| PAY-19 | HR (PREPARE) duyệt lương -> 403 | ✅ | ✅ |  |
| PAY-20 | Khóa khi chưa duyệt -> 409 | ✅ | ✅ |  |
| PS-02 | NV009 xem danh sách phiếu lương của mình | ✅ | ✅ |  |
| PS-03 | Xem chi tiết phiếu lương | ✅ | ✅ |  |
| PS-04 | Tải PDF phiếu lương | ✅ | ✅ |  |
| PS-05 | NV khác xem phiếu lương NV009 -> 404 | ✅ | ✅ |  |
| PS-06 | NV khác tải PDF -> 404 | ✅ | ✅ |  |
| PS-07 | Admin xem phiếu lương -> 403/404 | ✅ | ✅ |  |
| PADJ-01 | Adjustment cho kỳ chưa khóa -> 409 | ✅ | ✅ |  |
| PADJ-02 | Adjustment số tiền 0 -> 422 | ✅ | ✅ |  |
| PRM-01 | Employee xem tham số lương -> 403 | ✅ | ✅ |  |
| PRM-02 | HR xem tham số | ✅ | ✅ |  |
| PRM-04 | Tham số giá trị âm -> 422 | ✅ | — |  |
| PRM-05 | Sửa biểu thuế đang dùng cho kỳ đã khóa -> 409 | ✅ | ✅ |  |
| PAY-34 | Tạo kỳ lương lùi về trước các kỳ đã khóa (06/2026) bị chặn/cảnh báo | ❌ | ✅ | status=201 -> cho phép tạo kỳ cũ hơn kỳ đã khóa |
| RPT | /reports/payroll-fund?year=2026 -> 200 | ✅ | ✅ |  |
| RPT | /reports/payroll-fund?year=2026 -> 403 | ✅ | ✅ |  |
| RPT | /reports/headcount -> 200 | ✅ | ✅ |  |
| RPT | /reports/headcount -> 403 | ✅ | ✅ |  |
| RPT | /reports/ot-hours?year=2026 -> 200 | ✅ | ✅ |  |
| RPT | /reports/ot-hours?year=1900 -> 422 | ✅ | ✅ |  |
| RPT | /reports/payroll-fund/export?year=2026 -> 200 | ✅ | ✅ |  |
| RPT | /reports/headcount/export -> 200 | ✅ | ✅ |  |
| RPT | /dashboard/summary -> 200 | ✅ | ✅ |  |
| RPT | /audit-logs?size=5 -> 200 | ✅ | ✅ |  |
| RPT | /audit-logs?size=5 -> 403 | ✅ | ✅ |  |
| RPT | /audit-logs?size=5 -> 200 | ✅ | ✅ |  |
| RPT | /job-runs -> 200 | ✅ | ✅ |  |
| RPT-ADM | Admin xem audit kỳ lương bị ẩn before/after | ✅ | ✅ |  |
| RPT-ADM2 | Admin xem audit thay đổi lương (salary_record) bị ẩn số liệu | ✅ | — |  |
| PAY-22 | Giám đốc tự ghi quyết định xung đột -> 403 | ✅ | ✅ |  |
| PAY-24 | HR ghi nhận quyết định xung đột | ✅ | ✅ |  |
| PAY-25 | Giám đốc duyệt -> APPROVED | ✅ | ✅ |  |
| PAY-26 | Tính lại kỳ đã duyệt -> 409 | ✅ | ✅ |  |
| PAY-27 | Mở lại kỳ đã duyệt -> 409 | ✅ | ✅ |  |
| PAY-27b | Mở lại chốt công kỳ đã duyệt -> 409 | ✅ | — |  |
| PAY-29 | Finance khóa kỳ -> LOCKED | ✅ | ✅ |  |
| PAY-31 | Ngày chi trả ở tương lai xa (2030) -> 422 | ❌ | ✅ | status=200 -> chấp nhận ngày chi 2030 |
| PAY-32 | Ghi nhận chi trả -> PAID | ✅ | ✅ |  |
| PAY-33 | Ghi chi trả lần 2 -> 409 | ✅ | ✅ |  |
| PS-01 | Phiếu lương kỳ 07 được sinh sau khi khóa | ✅ | ✅ |  |
| PS-08 | NV009 thấy phiếu lương kỳ 07 | ✅ | — |  |
| PADJ-03 | Tạo adjustment truy lĩnh cho kỳ đã khóa | ✅ | ✅ |  |
| PADJ-05 | Adjustment truy thu -999.999.999 bị chặn/cảnh báo | ❌ | ✅ | status=201 -> chấp nhận |
| PADJ-06 | Người tạo tự duyệt adjustment -> 403 | ✅ | ✅ |  |
| PADJ-07 | Giám đốc duyệt adjustment | ✅ | ✅ |  |
| PAY-35 | Tính tay NV001 kỳ 07: Gross 33.230.000, BH 3.360.000, giảm trừ 27.900.000, TNCN 62.000 | ✅ | ✅ |  |
| PAY-36 | Tính tay NV009 kỳ 07: BH 8%/1,5%/1% trên 10tr, TNCN 0 | ✅ | — |  |
| PAY-02b | Employee xem chi tiết kỳ lương -> 403 | — | ✅ | Ca bổ sung ở lần 2 |
| PAY-07a | Tạo kỳ tháng 13 -> 422 | — | ✅ | Ca bổ sung ở lần 2 |
| PAY-34b | Tạo kỳ quá xa tương lai (06/2027) -> 422 | — | ✅ | Ca bổ sung ở lần 2 |
| PAY-07b | Employee tạo kỳ lương -> 403 | — | ✅ | Ca bổ sung ở lần 2 |
| PAY-21 | Giám đốc duyệt khi chưa có quyết định xung đột -> 409 | — | ✅ | Ca bổ sung ở lần 2 |
| PAY-23 | Ngày xác nhận ở tương lai -> 422 | — | ✅ | Ca bổ sung ở lần 2 |
| PAY-28 | HR khóa kỳ -> 403 | — | ✅ | Ca bổ sung ở lần 2 |
| PAY-30 | Chi trả thiếu số chứng từ -> 422 | — | ✅ | Ca bổ sung ở lần 2 |
| PADJ-04 | Trùng sourceRef -> 409 | — | ✅ | Ca bổ sung ở lần 2 |

### E. Thu nhập khác, doanh thu Sales — Lần 1: 12/16 · Lần 2: 16/16

| Mã | Nội dung kiểm tra | Lần 1 | Lần 2 | Ghi chú lần 1 |
|---|---|---|---|---|
| INC-01 | Employee tạo khoản thu nhập -> 403 | ✅ | ✅ |  |
| INC-02 | Số tiền âm -> 422 | ✅ | ✅ |  |
| INC-03 | Loại khoản sai -> 422 | ✅ | ✅ |  |
| INC-04 | Khoản thu nhập kỳ đã khóa -> 409 | ✅ | ✅ |  |
| INC-05 | Khấu trừ thiếu chứng từ -> 422 | ✅ | ✅ |  |
| INC-06 | Khấu trừ phạt tiền (bị cấm BLLĐ Điều 127) -> 422 | ✅ | ✅ |  |
| INC-07 | NV không tồn tại -> 404/422 | ❌ | ✅ | (409, 'REFERENCE_VIOLATION') |
| INC-08 | Năm 1900 -> 422 | ❌ | ✅ | status=201 |
| INC-09 | Số tiền cực lớn 10^15 -> 422 | ❌ | ✅ | status=500 INTERNAL_ERROR |
| INC-10 | HR tự tạo khoản thưởng cho chính mình bị chặn | ❌ | ✅ | status=201 -> HR được tạo thưởng cho bản thân (chỉ chặn bước xác nhận) |
| INC-11 | Xác nhận khi chưa phân loại thuế -> 422 | ✅ | ✅ |  |
| INC-12 | Người tạo tự xác nhận -> 403 | ✅ | ✅ |  |
| INC-13 | Giám đốc (APPROVE) xác nhận khoản | ✅ | ✅ |  |
| INC-14 | Employee chỉ thấy khoản của mình | ✅ | ✅ |  |
| INC-15 | Admin xem khoản thu nhập -> 403 | ✅ | ✅ |  |
| INC-16 | Doanh thu cho NV không phải Sales -> 422 NOT_SALES_OWNER | ✅ | ✅ |  |
