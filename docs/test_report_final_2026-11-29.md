# Báo cáo kiểm thử cuối cùng – HRFlow – 29/11/2026

> Phạm vi: toàn bộ backend (API, CSDL, job nền), frontend (giao diện nhiều vai trò, mobile), bảo mật, đồng thời, xuất Excel, luồng nghiệp vụ.
> Môi trường: nhánh `dev`, Docker Compose (PostgreSQL 16, Spring Boot, nginx), dữ liệu demo Flyway V1–V26. Mỗi nhóm kiểm thử chạy trên CSDL vừa khôi phục từ bản sao lưu sạch; sau khi kiểm thử CSDL đã được khôi phục lại.
> Báo cáo trước: `docs/test_report_full_2026-11-29.md` (lần 1, trước khi sửa). Báo cáo này là lần kiểm thử toàn diện cuối, mở rộng nhiều lần số ca.
>
> **Cập nhật sau báo cáo:** 5 lỗi còn lại (chấm dứt hợp đồng ngày tương lai, lương cơ bản bằng 0, MST 13 số, lọc nhật ký theo người thực hiện, vượt giới hạn đăng nhập theo IP) đã được sửa; xem báo cáo cuối kỳ `docs/BaoCao_CuoiKi_CNPM_HRFlow_v3.docx` Mục 6.3. Các ca trong báo cáo này phản ánh trạng thái trước đợt sửa đó.
>
> **Số liệu mới nhất (thay cho số 913 ca / 44 unit test bên dưới):** 57 unit test, 379 ca Playwright (335 API + 44 giao diện), 877 ca hồi quy Python (t1–t8, gồm cả nhóm email và mã hóa), độ phủ JaCoCo 90,3%; CI lần chạy #82 (02/12/2026) đạt cả 4 job.

## 1. Kết luận

- **Tổng số ca tự động đã chạy: 913 ca** (API/CSDL/bảo mật/luồng 834 + bộ KIOSK 35 + unit test 44), cộng **kiểm tra giao diện 11 nhóm** (Mục 6) và build/audit.
- **Kết quả: 913/913 ca tự động đạt (100%)**, 0 ca lỗi, 0 ca bỏ qua.
- Lượt kiểm thử mở rộng đã phát hiện **2 lỗi thật** (đều đã sửa và kiểm lại): race condition khi gửi đồng thời hai đơn nghỉ trùng ngày; điều chỉnh phép cho nhân viên không tồn tại trả lỗi 500.
- **Đánh giá “100%”:** mọi tình huống nằm trong phạm vi kiểm thử đều đạt. Tuy vậy không thể khẳng định “không còn lỗi nào” tuyệt đối; các giới hạn nằm ở Mục 8 (camera thật, email thật, tải lớn, tính đúng pháp lý của tham số cần HR/Finance xác nhận, tính năng chưa xây dựng). Mức tin cậy cho phạm vi đã kiểm: **cao**.

## 2. Cách kiểm thử

| Lớp | Cách làm | Công cụ |
|---|---|---|
| API | Gọi trực tiếp backend bằng 7 vai trò (Admin, HR, Giám đốc, Finance, Lead, Employee, KIOSK): ca đúng, ca biên, sai quyền, sai dữ liệu, tấn công | `test/regression/t1…t7`, `test/kiosk_attendance_api_test.py` |
| CSDL | Thử UPDATE/DELETE trái phép (phải bị trigger chặn) và 60 truy vấn kiểm tra nhất quán số liệu | `t6_integrity_security.py` |
| Đồng thời | Nhiều luồng gọi cùng lúc cùng một tài nguyên (duyệt, tạo trùng, đăng ký, quét QR, điều chỉnh phép…) | `t7_flows.py` |
| Excel | Mở file .xlsx xuất ra, so khớp từng nhân viên và tổng tiền với API | `t6` (openpyxl) |
| Giao diện | Trình duyệt tích hợp: 26 trang HR, phân quyền menu và chặn truy cập theo vai trò, mobile 375px, form, PDF, Excel | thủ công có ghi nhận |
| Unit | Engine lương, thuế, bảo hiểm, chấm công, OT, phép năm, định dạng dữ liệu, ghi xlsx | JUnit (44 ca) |

## 3. Tổng hợp kết quả

| Nhóm | Tệp | Số ca | Đạt | Tỷ lệ |
|---|---|---:|---:|---:|
| Nhóm 1 – Xác thực, phiên, bảo mật chung | `t1_auth.py` | 51 | 51 | 100% |
| Nhóm 2 – Nhân sự, hợp đồng, hồ sơ, tài khoản, grant, phòng ban | `t2_hr.py` | 125 | 125 | 100% |
| Nhóm 3 – Chấm công, điều chỉnh công, nghỉ phép, OT (cơ bản) | `t3_ops.py` | 89 | 89 | 100% |
| Nhóm 4 – Kỳ lương, phiếu lương, adjustment, tham số, báo cáo | `t4_payroll.py` | 72 | 72 | 100% |
| Nhóm 5 – Thu nhập khác, doanh thu Sales | `t5_income.py` | 16 | 16 | 100% |
| Nhóm 6 – Toàn vẹn CSDL, bảo mật HTTP, file Excel | `t6_integrity_security.py` | 143 | 143 | 100% |
| Nhóm 7 – Luồng sâu, đồng thời, vòng đời nhân sự, kiosk, doanh thu, danh mục, tham số/thuế | `t7_flows.py` | 338 | 338 | 100% |
| Bộ KIOSK sẵn có của nhóm | `kiosk_attendance_api_test.py` | 35 | 35 | 100% |
| Unit test backend | JUnit | 44 | 44 | 100% |
| **Tổng ca tự động** | | **913** | **913** | **100%** |

Kiểm tra bổ sung: `npm run build` thành công; `npm audit --omit=dev`: 0 lỗ hổng; bundle chính 54 KB (lazy-load theo trang).

## 4. Đánh giá từng mảng chức năng

| Mảng | Số ca | Đạt | Đánh giá | Ghi chú giới hạn |
|---|---:|---:|---|---|
| Xác thực, phiên, đổi mật khẩu, khóa tài khoản | 39 | 39 | ✅ 100% | Không thử hết hạn token thật (60 phút); chưa có 2FA |
| Bảo mật HTTP (CORS, header, injection, lộ thông tin) | 55 | 55 | ✅ 100% | Chưa quét bằng công cụ chuyên dụng (OWASP ZAP) |
| Nhân sự, hồ sơ, hợp đồng, phòng ban | 154 | 154 | ✅ 100% | — |
| Tài khoản, grant payroll, tuyến duyệt | 32 | 32 | ✅ 100% | — |
| Chấm công, bảng công, điều chỉnh công, máy quầy | 70 | 70 | ✅ 100% | Camera thật ở máy quầy chưa thử (báo cáo 28/11) |
| Nghỉ phép | 83 | 83 | ✅ 100% | — |
| Tăng ca (OT) | 80 | 80 | ✅ 100% | — |
| Kỳ lương, phiếu lương, adjustment | 81 | 81 | ✅ 100% | Kỳ 11/2026 chưa kết thúc nên luồng đầy đủ chạy trên kỳ thử 07/2026 |
| Tham số lương, biểu thuế | 23 | 23 | ✅ 100% | Giá trị tham số cần HR/Finance xác nhận pháp lý (Mục 7) |
| Thu nhập khác, doanh thu Sales | 46 | 46 | ✅ 100% | — |
| Báo cáo, dashboard, audit, thông báo, danh mục | 58 | 58 | ✅ 100% | Chưa thử gửi email thật |
| Toàn vẹn CSDL | 64 | 64 | ✅ 100% | — |
| Xuất Excel | 36 | 36 | ✅ 100% | Đã đọc bằng thư viện; chưa mở bằng Excel desktop thật |
| Đồng thời | 10 | 10 | ✅ 100% | 10 kịch bản, tối đa 20 luồng; chưa thử tải hàng trăm người dùng |

## 5. Lỗi phát hiện và đã sửa trong lượt kiểm thử cuối

| # | Mã ca | Hiện tượng | Nguyên nhân | Cách sửa | Kiểm lại |
|---|---|---|---|---|---|
| 1 | CON-03 (nhóm 7, đồng thời) | Hai đơn nghỉ nháp cùng ngày gửi đồng thời đều thành PENDING | Kiểm tra trùng ngày và ghi trạng thái không tuần tự theo nhân viên | Khóa dòng nhân viên (`SELECT … FOR UPDATE`) trong bước gửi đơn (`LeaveService.doSubmit`) | ✅ đạt |
| 2 | LV-40 | Điều chỉnh quỹ phép cho nhân viên không tồn tại trả HTTP 500 | Không kiểm tra nhân viên tồn tại trước khi tự tạo quỹ phép | Trả 404 “Không tìm thấy nhân viên” (`LeaveService.adjustBalanceFor`) | ✅ đạt |

Các ca lỗi khác ở lần chạy đầu của nhóm 7 là do kịch bản (dùng nhân viên đã nghỉ việc trong dữ liệu demo, thiếu trường bắt buộc, kỳ vọng sai quyền) và đã chỉnh cho đúng thiết kế:

- NV050 trong dữ liệu demo đã nghỉ việc nên không đăng nhập được → dùng NV049.
- Báo cáo nhân sự mặc định tính mọi người chưa nghỉ việc (gồm đang tiếp nhận); chỉ khi lọc `status=ACTIVE` mới bằng số “đang làm việc” trên dashboard → là định nghĩa, không phải lỗi.
- HR Lead có grant `VIEW` nên được xem báo cáo quỹ lương → kịch bản dùng Manager không có grant để kiểm tra chặn.

## 6. Kiểm tra giao diện (trình duyệt)

| Mã | Nội dung | Kết quả |
|---|---|---|
| UI-01 | Đăng nhập để trống → báo “Vui lòng nhập đầy đủ email và mật khẩu” (tiếng Việt, kiểm tra phía trình duyệt) | ✅ |
| UI-02 | HR: 26 trang (tổng quan, nhân viên, chi tiết NV, phòng ban, hợp đồng, chấm công, nghỉ phép, quỹ phép, duyệt phép, OT ×4, kỳ lương, chi tiết kỳ, cấu hình lương, phiếu lương, thu nhập, báo cáo, tài khoản, tuyến duyệt, nhật ký, thông báo, danh mục, hồ sơ) hiển thị, không banner lỗi, không NaN/undefined | ✅ |
| UI-03 | Employee: menu đúng vai trò (9 mục); vào /payroll, /accounts, /employees → trang “Bạn không có quyền truy cập” | ✅ |
| UI-04 | Admin: menu đúng (9 mục, không có hợp đồng/lương); /contracts và /payroll bị chặn; /employees, /audit hiển thị | ✅ |
| UI-05 | Form tạo nhân viên: báo lỗi từng trường (SĐT, CCCD…), chức danh lọc theo phòng ban, ô tìm quản lý | ✅ |
| UI-06 | Trang Quỹ phép nhân viên: điều chỉnh âm vượt số dư → hiện lỗi “làm số dư phép âm” | ✅ |
| UI-07 | Nút “Xuất Excel” kỳ lương tải đúng tên `bang-luong-2026-10.xlsx` | ✅ |
| UI-08 | Tạo PDF phiếu lương dưới Content-Security-Policy mới, không lỗi console | ✅ |
| UI-09 | Mobile 375px: dashboard, danh sách NV, form tạo NV, chi tiết kỳ lương, quỹ phép, báo cáo, thu nhập, nhật ký → không tràn ngang | ✅ |
| UI-10 | Không lỗi console (ngoài 401 chủ động khi thử đăng nhập sai) | ✅ |
| UI-11 | QR chấm công: hiện mã, đếm ngược 15 giây, tự làm mới | ✅ |

## 7. Quan sát và quyết định thiết kế (không phải lỗi)

| Nội dung | Mô tả | Khuyến nghị |
|---|---|---|
| Admin xem được danh sách tham số lương (chỉ đọc) | Admin không tạo/sửa được (403). Ma trận phân quyền ghi Admin “chỉ cấu hình kỹ thuật” | Chấp nhận; muốn chặt hơn thì bỏ quyền đọc của Admin |
| 9 tham số còn `NEEDS_REVIEW` | Giới hạn OT ngày/tháng/năm, lương tối thiểu vùng II–IV, thuế 10%, thuế không cư trú | HR/Finance đối chiếu văn bản pháp luật và xác nhận trước khi dùng thật |
| Dữ liệu demo dùng trạng thái `VERIFIED_SIM` | Giá trị mô phỏng đã xác nhận cho demo | Chuyển sang `CONFIRMED` với căn cứ thật khi triển khai |
| Khóa JWT mặc định trong `application.yml` | Có giá trị dự phòng khi không đặt `APP_JWT_SECRET` (docker-compose bắt buộc đặt) | Khi triển khai thật phải đặt biến môi trường |
| JWT lưu `localStorage` | Đã giảm rủi ro bằng CSP và header bảo mật | Cân nhắc cookie HttpOnly nếu mở ra Internet |
| Báo cáo nhân sự mặc định gồm cả “đang tiếp nhận” | Khác số “đang làm việc” trên dashboard | Ghi chú rõ trên giao diện nếu cần |

## 8. Giới hạn của lần kiểm thử

1. Camera thật ở máy quầy (báo cáo 28/11: bị chặn vì máy không có webcam).
2. Gửi email thật (mới có hàng đợi và cấu hình mailpit).
3. Tải lớn: chưa thử hàng trăm người dùng đồng thời; đã đo tính lương 93 nhân viên ≈ 3 giây.
4. Mở file Excel bằng Excel desktop: file đã được đọc lại bằng thư viện và kiểm tra cấu trúc nhưng chưa xem trực tiếp trên Excel.
5. Trình duyệt khác (Safari, Firefox) và thiết bị thật chưa thử; mới thử trình duyệt tích hợp (Chromium).
6. Tính đúng pháp lý của tham số lương/thuế/bảo hiểm phụ thuộc xác nhận của HR/Finance (Mục 7).
7. Tính năng chưa xây dựng (Mục 5 báo cáo lần 1): BHXH phần doanh nghiệp, file chi lương ngân hàng, D02-TS, 05/KK, quyết toán TNCN, import Excel, quên mật khẩu, 2FA, ca đêm, chấm công offline.

## 9. Cách chạy lại

```powershell
docker compose up -d --build
# Sao lưu CSDL trước (các bộ kiểm thử ghi dữ liệu thật)
docker compose exec -T db pg_dump -U hr_payroll -d hr_payroll -Fc > backup.dump
# Chạy từng nhóm trên CSDL sạch (khôi phục từ backup.dump giữa các nhóm)
$env:HRFLOW_API="http://localhost:8000/api/v1"
python test/regression/t1_auth.py   # tương tự t2_hr, t3_ops, t4_payroll, t5_income, t6_integrity_security, t7_flows
python test/kiosk_attendance_api_test.py
cd backend; ./mvnw test
```

## 10. Phụ lục – danh sách toàn bộ ca kiểm thử

Ký hiệu: ✅ đạt. Cột “Ghi chú” chỉ dùng cho ca mang tính thông tin.

### Nhóm 1 – Xác thực, phiên, bảo mật chung (51 ca)

| Mã | Nội dung kiểm tra | KQ | Ghi chú |
|---|---|---|---|
| AUTH-01 | Đăng nhập đúng admin@hnqmedia.com | ✅ |  |
| AUTH-01 | Đăng nhập đúng nv004@hnqmedia.com | ✅ |  |
| AUTH-01 | Đăng nhập đúng nv001@hnqmedia.com | ✅ |  |
| AUTH-01 | Đăng nhập đúng nv003@hnqmedia.com | ✅ |  |
| AUTH-01 | Đăng nhập đúng nv008@hnqmedia.com | ✅ |  |
| AUTH-01 | Đăng nhập đúng nv009@hnqmedia.com | ✅ |  |
| AUTH-01 | Đăng nhập đúng kiosk.letan@hnqmedia.com | ✅ |  |
| AUTH-02 | Email không phân biệt hoa thường | ✅ |  |
| AUTH-03 | Sai mật khẩu -> 401 INVALID_CREDENTIALS | ✅ |  |
| AUTH-04 | Email không tồn tại -> cùng thông báo (không lộ tài khoản) | ✅ |  |
| AUTH-05 | Thiếu email/mật khẩu -> 422 | ✅ |  |
| AUTH-06 | Email sai định dạng -> 422 | ✅ |  |
| AUTH-07 | SQL injection ở email -> không đăng nhập được | ✅ |  |
| AUTH-08 | JSON hỏng -> 422 | ✅ |  |
| AUTH-09 | Sai 5 lần -> ACCOUNT_TEMP_LOCKED | ✅ |  |
| AUTH-10 | Đang khóa tạm: mật khẩu đúng vẫn bị chặn, có số phút còn lại | ✅ |  |
| AUTH-11 | Không token -> 401 | ✅ |  |
| AUTH-12 | Token hỏng -> 401 | ✅ |  |
| AUTH-13 | Sửa payload JWT (đổi sub) -> 401 | ✅ |  |
| AUTH-14 | JWT alg=none -> 401 | ✅ |  |
| AUTH-15 | /auth/me trả grants, teamSize, approver | ✅ |  |
| AUTH-16 | Refresh token -> token mới | ✅ |  |
| AUTH-17 | Token cũ vẫn dùng được sau refresh (không xoay vòng) | ✅ |  |
| AUTH-18 | Logout thu hồi token | ✅ |  |
| AUTH-19 | Logout 1 thiết bị thu hồi luôn mọi phiên khác (token_version) | ✅ |  |
| AUTH-20 | Đổi MK: sai MK hiện tại -> 422 | ✅ |  |
| AUTH-21 | Đổi MK: không đạt chính sách -> 422 PASSWORD_POLICY | ✅ |  |
| AUTH-22 | Đổi MK thành công trả token mới | ✅ |  |
| AUTH-23 | Token cũ bị thu hồi sau đổi MK | ✅ |  |
| AUTH-24 | Đổi MK trùng MK cũ -> PASSWORD_REUSED | ✅ |  |
| AUTH-25 | Admin reset MK trả MK tạm đạt chính sách | ✅ |  |
| AUTH-26 | Đăng nhập MK tạm -> mustChangePassword=true | ✅ |  |
| AUTH-27 | Backend chặn gọi API nghiệp vụ khi chưa đổi MK tạm | ✅ |  |
| AUTH-28 | KIOSK gọi /employees -> 403 | ✅ |  |
| AUTH-28 | KIOSK gọi /attendance/today -> 403 | ✅ |  |
| AUTH-28 | KIOSK gọi /payroll/periods -> 403 | ✅ |  |
| AUTH-28 | KIOSK gọi /accounts -> 403 | ✅ |  |
| AUTH-28 | KIOSK gọi /notifications -> 403 | ✅ |  |
| AUTH-29 | HR gọi /kiosk/me -> 403 | ✅ |  |
| API-01 | Sai method (DELETE /employees) -> 405 | ✅ |  |
| API-02 | Sai Content-Type -> 415 | ✅ |  |
| API-03 | Đường dẫn không tồn tại -> 404 | ✅ |  |
| API-04 | Path id sai kiểu -> 422 | ✅ |  |
| API-05 | page âm/size cực lớn được kiểm soát | ✅ |  |
| API-06 | GET /health public | ✅ |  |
| SEC-01 | Swagger/OpenAPI không mở công khai | ✅ |  |
| SEC-02 | /actuator/env không lộ | ✅ |  |
| SEC-03 | CORS chặn origin lạ | ✅ |  |
| SEC-04 | Frontend có header X-Frame-Options/CSP | ✅ |  |
| SEC-05 | Frontend không lộ phiên bản nginx | ✅ |  |
| FE-00 | SPA deep-link (F5 tại /employees/123) trả index.html | ✅ |  |

### Nhóm 2 – Nhân sự, hợp đồng, hồ sơ, tài khoản, grant, phòng ban (125 ca)

| Mã | Nội dung kiểm tra | KQ | Ghi chú |
|---|---|---|---|
| EMP-01 | HR xem toàn bộ nhân viên | ✅ |  |
| EMP-02 | Employee xem danh sách nhân sự -> 403 | ✅ |  |
| EMP-03 | Manager (Lead) chỉ thấy team | ✅ |  |
| EMP-04 | Admin chỉ thấy định danh tối thiểu (ẩn phone/manager) | ✅ |  |
| EMP-05 | Tìm kiếm theo mã | ✅ |  |
| EMP-06 | Tìm kiếm chuỗi SQL injection không lỗi | ✅ |  |
| EMP-07 | Lọc status không hợp lệ -> 422 (hoặc rỗng) | ✅ |  |
| EMP-08 | Employee xem hồ sơ người khác -> 404 | ✅ |  |
| EMP-09 | Employee xem hồ sơ chính mình FULL | ✅ |  |
| EMP-10 | Manager xem nhân viên team BASIC, ẩn CCCD/STK | ✅ |  |
| EMP-11 | IDOR: Employee xem salaries của người khác -> 404 | ✅ |  |
| EMP-12 | Manager xem salaries (nhạy cảm) của team -> 404 | ✅ |  |
| EMP-11 | IDOR: Employee xem allowances của người khác -> 404 | ✅ |  |
| EMP-12 | Manager xem allowances (nhạy cảm) của team -> 404 | ✅ |  |
| EMP-11 | IDOR: Employee xem dependents của người khác -> 404 | ✅ |  |
| EMP-12 | Manager xem dependents (nhạy cảm) của team -> 404 | ✅ |  |
| EMP-11 | IDOR: Employee xem insurance-profiles của người khác -> 404 | ✅ |  |
| EMP-12 | Manager xem insurance-profiles (nhạy cảm) của team -> 404 | ✅ |  |
| EMP-11 | IDOR: Employee xem tax-profiles của người khác -> 404 | ✅ |  |
| EMP-12 | Manager xem tax-profiles (nhạy cảm) của team -> 404 | ✅ |  |
| EMP-11 | IDOR: Employee xem assignments của người khác -> 404 | ✅ |  |
| EMP-12 | Manager xem assignments (nhạy cảm) của team -> 404 | ✅ |  |
| EMP-13 | Employee xem lương của chính mình | ✅ |  |
| EMP-14 | Nhân viên không tồn tại -> 404 | ✅ |  |
| EMP-15 | Employee tạo nhân viên -> 403 | ✅ |  |
| EMP-16 | Admin tạo nhân viên -> 403 | ✅ |  |
| EMP-17 | Tạo NV: Ngày sinh tương lai -> 422 | ✅ |  |
| EMP-18 | Tạo NV: Chưa đủ 18 tuổi -> 422 | ✅ |  |
| EMP-19 | Tạo NV: Loại nhân sự sai -> 422 | ✅ |  |
| EMP-20 | Tạo NV: Thiếu vùng lương -> 422 | ✅ |  |
| EMP-21 | Tạo NV: Phòng ban không tồn tại -> 422 | ✅ |  |
| EMP-22 | Tạo NV: Email công việc sai định dạng -> 422 | ✅ |  |
| EMP-23 | Tạo NV: Thiếu họ tên -> 422 | ✅ |  |
| EMP-24 | Tạo NV: Trùng mã nhân viên NV001 -> 409 | ✅ |  |
| EMP-25 | Tạo NV: Trùng email công việc -> 409 | ✅ |  |
| EMP-26 | Tạo NV: CCCD sai định dạng (chữ, 3 ký tự) -> 422 | ✅ |  |
| EMP-27 | Tạo NV: SĐT sai định dạng -> 422 | ✅ |  |
| EMP-28 | Tạo NV: Chức danh không thuộc phòng ban (DIRECTOR vào Content) -> 422 | ✅ |  |
| EMP-29 | Tạo NV: Ngày vào làm quá xa tương lai (2099) -> 422 | ✅ |  |
| EMP-30 | Tạo NV: Quản lý trực tiếp không tồn tại -> 422 | ✅ |  |
| EMP-31 | Họ tên chứa HTML được lưu nguyên văn (FE phải escape) | ✅ |  |
| EMP-45 | Tạo NV trùng email công việc khác hoa/thường (NV001@HNQMEDIA.COM) -> 409 | ✅ |  |
| EMP-32 | HR tạo nhân viên hợp lệ -> 201, trạng thái ONBOARDING | ✅ |  |
| EMP-33 | Kích hoạt khi thiếu hồ sơ -> 422 ONBOARDING_INCOMPLETE | ✅ |  |
| EMP-34 | Onboarding-check liệt kê thiếu HĐ/thuế/BH/tuyến duyệt | ✅ |  |
| CON-01 | Tạo HĐ: Loại HĐ sai -> 422 | ✅ |  |
| CON-02 | Tạo HĐ: Ngày kết thúc trước ngày bắt đầu -> 422 | ✅ |  |
| CON-03 | Tạo HĐ: HĐ xác định thời hạn thiếu ngày kết thúc -> 422 | ✅ |  |
| CON-04 | Tạo HĐ: HĐ không thời hạn có ngày kết thúc -> 422 | ✅ |  |
| CON-05 | Tạo HĐ: Lương âm -> 422 | ✅ |  |
| CON-06 | Tạo HĐ: Lương dưới tối thiểu vùng I (1.000.000) cho FULL_TIME -> 422 | ✅ |  |
| CON-07 | Tạo HĐ: HĐ xác định thời hạn > 36 tháng (BLLĐ Điều 20) -> 422 | ✅ |  |
| CON-08 | Tạo HĐ: HĐ thử việc > 60 ngày (BLLĐ Điều 25) -> 422 | ✅ |  |
| CON-09 | Tạo HĐ: Ngày ký sau ngày bắt đầu -> 422 | ✅ |  |
| CON-10 | Tạo HĐ hợp lệ cho NV ONBOARDING -> DRAFT | ✅ |  |
| CON-11 | HĐ chồng lấn thời gian -> 409 | ✅ |  |
| CON-12 | Trùng số HĐ -> 409 | ✅ |  |
| CON-13 | Employee chỉ thấy HĐ của mình | ✅ |  |
| CON-14 | Employee xem HĐ người khác -> 404 | ✅ |  |
| CON-15 | Admin xem HĐ -> 403 | ✅ |  |
| CON-16 | Dữ liệu in HĐ có người đại diện, lương | ✅ |  |
| CON-17 | Lọc HĐ sắp hết hạn 30 ngày | ✅ |  |
| REC-01 | Lương < tối thiểu vùng qua API salaries -> 422 BELOW_MIN_WAGE | ✅ |  |
| REC-02 | Lương hiệu lực trước bản ghi gần nhất -> 409 | ✅ |  |
| REC-03 | Employee tự tăng lương -> 403 | ✅ |  |
| REC-04 | BH tham gia nhưng mức đóng 0 -> 422 | ✅ |  |
| REC-05 | Mức đóng BH < lương tối thiểu vùng -> 422 | ✅ |  |
| REC-06 | Thêm hồ sơ BH hợp lệ | ✅ |  |
| REC-07 | Cam kết 08 thiếu hồ sơ -> 422 | ✅ |  |
| REC-08 | MST sai định dạng (abc) -> 422 | ✅ |  |
| REC-09 | Người phụ thuộc đã xác minh thiếu giấy tờ -> 422 | ✅ |  |
| REC-10 | Quan hệ người phụ thuộc không hợp lệ (XYZ) -> 422 | ✅ |  |
| REC-11 | Thêm phụ cấp ăn trưa | ✅ |  |
| REC-12 | Phụ cấp cùng loại chồng lấn -> 409 | ✅ |  |
| REC-13 | Tự làm quản lý chính mình -> 422 | ✅ |  |
| ROU-01 | Tuyến duyệt tự duyệt -> 422 | ✅ |  |
| ROU-02 | Người dự phòng thiếu văn bản chỉ định -> 422 | ✅ |  |
| ROU-03 | Cập nhật tuyến duyệt hợp lệ | ✅ |  |
| ROU-04 | Employee sửa tuyến duyệt -> 403 | ✅ |  |
| EMP-35 | Kích hoạt sau khi đủ hồ sơ -> ACTIVE | ✅ |  |
| CON-18 | HĐ DRAFT tự chuyển ACTIVE khi kích hoạt | ✅ |  |
| ACC-01 | HR đề nghị role ADMIN cho nhân viên -> 422 | ✅ |  |
| ACC-02 | Employee tạo đề nghị cấp TK -> 403 | ✅ |  |
| ACC-03 | HR tạo đề nghị cấp TK | ✅ |  |
| ACC-04 | Đề nghị trùng -> 409 | ✅ |  |
| ACC-05 | HR tự xử lý đề nghị -> 403 | ✅ |  |
| ACC-06 | Admin xử lý đề nghị -> tạo TK + MK tạm | ✅ |  |
| ACC-07 | Xử lý lại đề nghị đã DONE -> 409 | ✅ |  |
| ACC-08 | NV mới đăng nhập bằng MK tạm | ✅ |  |
| ACC-08b | NV dùng MK tạm gọi API nghiệp vụ -> 403 PASSWORD_CHANGE_REQUIRED | ✅ |  |
| ACC-08c | NV đổi MK tạm thành công | ✅ |  |
| LEA-B1 | NV mới có quỹ phép năm (tự cấp theo tháng làm việc) | ✅ |  |
| LEA-B2 | HR có id quỹ phép để điều chỉnh cho NV mới | ✅ |  |
| ACC-09 | Role không hợp lệ -> 422 | ✅ |  |
| ACC-10 | NV đã có TK -> 409 | ✅ |  |
| ACC-11 | KIOSK thiếu điểm chấm công -> 422 | ✅ |  |
| ACC-12 | Admin gắn hồ sơ NV -> 422 | ✅ |  |
| ACC-13 | MK tạm yếu -> 422 | ✅ |  |
| ACC-14 | Admin tự khóa mình -> 422 | ✅ |  |
| ACC-15 | Admin tự đổi role -> 403 | ✅ |  |
| ACC-16 | Khóa TK -> token hiện tại bị thu hồi ngay | ✅ |  |
| ACC-17 | TK bị khóa không đăng nhập được | ✅ |  |
| ACC-18 | Mở khóa -> đăng nhập lại được | ✅ |  |
| ACC-19 | Khóa TK không tồn tại -> 404 | ✅ |  |
| ACC-20 | HR xem danh sách TK -> 403 | ✅ |  |
| GRA-01 | Cấp grant lương cho Admin -> 422 | ✅ |  |
| GRA-02 | Quyền payroll không hợp lệ -> 422 | ✅ |  |
| GRA-03 | Grant cho kỳ lương không tồn tại -> 404/422 | ✅ |  |
| GRA-04 | Grant trùng (cùng quyền, đang hiệu lực) bị chặn | ✅ |  |
| GRA-05 | Một người giữ cả PREPARE và APPROVE bị cảnh báo/chặn (SoD) | ✅ |  |
| GRA-06 | Thu hồi grant đã thu hồi -> 409 | ✅ |  |
| DEP-01 | Trùng mã phòng ban -> 409 | ✅ |  |
| DEP-02 | Employee tạo phòng ban -> 403 | ✅ |  |
| DEP-03 | HR tạo phòng ban | ✅ |  |
| DEP-04 | Ngừng phòng ban còn nhân sự -> 409 | ✅ |  |
| DEP-05 | Tạo NV vào phòng ban đã ngừng hoạt động -> 422 | ✅ |  |
| EMP-36 | Sửa với version cũ -> 409 VERSION_CONFLICT | ✅ |  |
| EMP-37 | NV tự sửa SĐT | ✅ |  |
| EMP-38 | NV tự sửa SĐT không hợp lệ -> 422 | ✅ |  |
| EMP-39 | Admin (không hồ sơ) sửa /me/profile -> 403 | ✅ |  |
| EMP-40 | Nghỉ việc trước ngày vào làm -> 422 | ✅ |  |
| EMP-41 | Cho nghỉ việc ngày tương lai | ✅ |  |
| EMP-42 | Nghỉ việc tương lai: trạng thái vẫn ACTIVE tới ngày nghỉ | ✅ |  |
| EMP-43 | Nghỉ việc tương lai: vẫn đăng nhập được (BUG-13) | ✅ |  |
| EMP-44 | Nghỉ việc tương lai: HĐ vẫn hiệu lực đến ngày nghỉ | ✅ |  |

### Nhóm 3 – Chấm công, điều chỉnh công, nghỉ phép, OT (cơ bản) (89 ca)

| Mã | Nội dung kiểm tra | KQ | Ghi chú |
|---|---|---|---|
| ATT-10 | Bảng công tháng 13 -> 422 | ✅ |  |
| ATT-11 | Bảng công tháng 0 -> 422 | ✅ |  |
| ATT-12 | Review tháng 13 -> 422 | ✅ |  |
| ATT-13 | Employee xem bảng công người khác -> 404 | ✅ |  |
| ATT-14 | Manager xem bảng công team | ✅ |  |
| ATT-15 | Admin xem bảng công -> 403 | ✅ |  |
| PERF-01 | HR rà soát công tháng (100+ NV) < 3s (thực tế 1365 ms) | ✅ |  |
| PERF-02 | Danh sách chấm công toàn công ty < 2s (443 ms, 2000 dòng) | ✅ |  |
| ATT-16 | Lọc chấm công theo trạng thái | ✅ |  |
| KIO-20 | Gửi dữ liệu không phải ảnh (giả JPEG) -> 422 | ✅ |  |
| ADJ-01 | Điều chỉnh công ngày tương lai -> 422 | ✅ |  |
| ADJ-02 | Thiếu minh chứng -> 422 EVIDENCE_REQUIRED | ✅ |  |
| ADJ-03 | Giờ ra trước giờ vào -> 422 | ✅ |  |
| ADJ-04 | Employee tạo điều chỉnh cho người khác -> 422 | ✅ |  |
| ADJ-05 | Điều chỉnh công tháng đã khóa (10/2026) -> 409 PERIOD_FROZEN | ✅ |  |
| ADJ-06 | Giờ vào khác ngày công -> 422 | ✅ |  |
| ADJ-07 | Tạo điều chỉnh công hợp lệ | ✅ |  |
| ADJ-08 | Tạo trùng điều chỉnh cùng ngày khi đang PENDING -> 409 | ✅ |  |
| ADJ-09 | Employee tự duyệt -> 403 | ✅ |  |
| ADJ-10 | Employee khác duyệt -> 403 | ✅ |  |
| ADJ-11 | Từ chối không lý do -> 422 | ✅ |  |
| ADJ-12 | Manager trực tiếp duyệt điều chỉnh | ✅ |  |
| ADJ-13 | Duyệt lại đơn đã duyệt -> 409 | ✅ |  |
| ADJ-14 | Bản ghi công cập nhật CONFIRMED, có giờ làm | ✅ |  |
| ATT-17 | HR đánh vắng ngày NV đã có đơn nghỉ được duyệt -> 409 | ✅ |  |
| ATT-18 | Đánh vắng vào Chủ nhật (ngày nghỉ) -> 422 | ✅ |  |
| ATT-19 | Admin tạo điểm chấm công -> 403 (chỉ HR) | ✅ |  |
| LEA-20 | Preview đơn rơi vào T7-CN -> 0 ngày / NO_WORKING_TIME | ✅ |  |
| LEA-21 | Gửi đơn 0 ngày làm việc (T7-CN) -> 422 | ✅ |  |
| LEA-22 | Preview đơn nghỉ đúng ngày lễ 01/01/2027 -> 0 ngày | ✅ |  |
| LEA-23 | Ngày kết thúc trước ngày bắt đầu -> 422 | ✅ |  |
| LEA-24 | Khoảng nghỉ > 3 tháng -> 422 | ✅ |  |
| LEA-25 | Nghỉ ốm thiếu minh chứng -> 422 EVIDENCE_REQUIRED | ✅ |  |
| LEA-26 | Loại nghỉ không tồn tại -> 422 | ✅ |  |
| LEA-27 | Vượt số dư phép năm -> 422 INSUFFICIENT_BALANCE | ✅ |  |
| LEA-28 | Nghỉ theo giờ: giờ kết thúc trước bắt đầu -> 422 | ✅ |  |
| LEA-29 | Đơn vị nghỉ không hợp lệ -> 422 | ✅ |  |
| LEA-30 | Gửi đơn phép năm 1 ngày -> PENDING, có người duyệt | ✅ |  |
| LEA-31 | Đơn trùng ngày với đơn đang chờ -> 409 LEAVE_OVERLAP | ✅ |  |
| LEA-32 | Tự duyệt đơn của mình -> 403 | ✅ |  |
| LEA-33 | HR không nằm trên tuyến duyệt -> 403 | ✅ |  |
| LEA-34 | Người dự phòng duyệt khi người chính vẫn có mặt -> 403/422 | ✅ |  |
| LEA-35 | Đơn xuất hiện trong hộp duyệt của Lead | ✅ |  |
| LEA-36 | Lead nhận thông báo đơn chờ duyệt | ✅ |  |
| LEA-37 | Từ chối không lý do -> 422 | ✅ |  |
| LEA-38 | Lead duyệt đơn | ✅ |  |
| LEA-39 | Duyệt xong trừ 1 ngày phép | ✅ |  |
| LEA-40 | Hủy trực tiếp đơn đã duyệt -> 409 | ✅ |  |
| LEA-41 | Gửi yêu cầu hủy đơn đã duyệt | ✅ |  |
| LEA-42 | Duyệt hủy -> hoàn lại phép, đơn gốc CANCELLED | ✅ |  |
| LEA-43 | Đơn nghỉ trong tháng đã khóa lương -> 409 | ✅ |  |
| LEA-44 | Đơn nghỉ phép năm hồi tố (ngày đã qua, NV đã có chấm công) bị chặn/cảnh báo | ✅ |  |
| LEA-45 | NV khác xem đơn nghỉ của NV009 -> 404 | ✅ |  |
| LEA-46 | Employee xem quỹ phép toàn công ty -> 403 | ✅ |  |
| LEA-47 | Điều chỉnh quỹ phép làm số dư âm (-100) -> 422 | ✅ |  |
| PERF-03 | HR xem quỹ phép toàn công ty < 2s (637 ms) | ✅ |  |
| OT-20 | Lập lịch OT ngày đã qua -> 422 | ✅ |  |
| OT-21 | Giờ kết thúc trước bắt đầu -> 422 | ✅ |  |
| OT-22 | Không chọn nhân viên -> 422 | ✅ |  |
| OT-23 | Manager mời NV ngoài team -> 403 | ✅ |  |
| OT-24 | OT trùng giờ làm việc theo lịch (T2 9-11h) -> 422 | ✅ |  |
| OT-25 | OT 6 giờ/ngày vượt giới hạn 4h -> 422 OT_LIMIT_DAY | ✅ |  |
| OT-26 | Employee lập lịch OT -> 403 | ✅ |  |
| OT-27 | Admin lập lịch OT -> 403 | ✅ |  |
| OT-28 | Lead lập lịch OT T7 05/12 8-11h | ✅ |  |
| OT-29 | Đăng ký lịch chưa công bố -> 409 | ✅ |  |
| OT-30 | Lập lịch OT thứ 2 chồng giờ với lịch đã có cho cùng NV -> 422 | ✅ |  |
| OT-36 | Không thể đăng ký 2 OT chồng giờ: lịch chồng giờ bị chặn ngay từ khâu lập lịch (OT_OVERLAP) | ✅ |  |
| OT-31 | Đăng ký không đồng ý -> 422 CONSENT_REQUIRED | ✅ |  |
| OT-32 | NV không được mời đăng ký -> 404 | ✅ |  |
| OT-33 | Đăng ký ngoài khung lịch -> 422 | ✅ |  |
| OT-34 | Đăng ký OT hợp lệ (180 phút) | ✅ |  |
| OT-35 | Đăng ký trùng -> 409 | ✅ |  |
| OT-37 | Duyệt số phút > đăng ký -> 422 | ✅ |  |
| OT-38 | Tự duyệt OT -> 403 | ✅ |  |
| OT-39 | Lead duyệt 120/180 phút | ✅ |  |
| OT-40 | Xác nhận giờ thực tế trước ngày OT -> 422 | ✅ |  |
| OT-41 | Ghi OT ngoài lịch 19h-21h 27/11 | ✅ |  |
| OT-42 | Ghi OT ngoài lịch trùng khoảng giờ đã ghi -> 409 | ✅ |  |
| OT-43 | OT ngoài lịch trùng giờ làm chính thức (9h-11h T6) -> 422 | ✅ |  |
| OT-44 | OT ngoài lịch ngày tương lai -> 422 | ✅ |  |
| OT-45 | OT 23h-01h tách 2 ngày (BUG-14) | ✅ |  |
| OT-46 | Tự xác minh OT ngoài lịch -> 403 | ✅ |  |
| OT-47 | Từ chối OT ngoài lịch không lý do -> 422 | ✅ |  |
| OT-48 | Lead xác minh OT ngoài lịch | ✅ |  |
| OT-49 | Employee hủy lịch OT -> 403 | ✅ |  |
| OT-50 | Lead hủy lịch (chưa có giờ thực tế) -> đăng ký bị hủy theo | ✅ |  |
| OT-51 | Đăng ký của lịch bị hủy chuyển CANCELLED | ✅ |  |
| OT-52 | NV nhận thông báo khi lịch OT bị hủy | ✅ |  |

### Nhóm 4 – Kỳ lương, phiếu lương, adjustment, tham số, báo cáo (72 ca)

| Mã | Nội dung kiểm tra | KQ | Ghi chú |
|---|---|---|---|
| PAY-01 | Employee xem danh sách kỳ lương -> 403 | ✅ |  |
| PAY-02 | Admin xem danh sách kỳ lương -> 403 | ✅ |  |
| PAY-02b | Employee xem chi tiết kỳ lương -> 403 | ✅ |  |
| PAY-03 | Manager thường xem dòng lương -> 403 | ✅ |  |
| PAY-04 | Finance (VIEW) xem dòng lương | ✅ |  |
| PAY-05 | Xuất bảng lương ra Excel (.xlsx) với quyền VIEW | ✅ |  |
| PAY-05b | Xuất CSV rút gọn có BOM UTF-8 (tương thích cũ) | ✅ |  |
| PAY-06 | Giám đốc (chỉ APPROVE) xuất CSV -> 403 | ✅ |  |
| PAY-07a | Tạo kỳ tháng 13 -> 422 | ✅ |  |
| PAY-34 | Tạo kỳ cũ hơn kỳ đã khóa (06/2026) -> 409 | ✅ |  |
| PAY-34b | Tạo kỳ quá xa tương lai (06/2027) -> 422 | ✅ |  |
| PAY-07b | Employee tạo kỳ lương -> 403 | ✅ |  |
| PAY-07 | Tính lương khi chưa chốt công -> 422 | ✅ |  |
| PAY-08 | Giám đốc chốt công -> 403 | ✅ |  |
| PAY-09 | HR chốt công kỳ 07 | ✅ |  |
| PAY-10 | Sau chốt công: sửa công tháng 07 -> 409 PERIOD_FROZEN | ✅ |  |
| PAY-11 | Mở lại chốt công | ✅ |  |
| PAY-12 | Tính lương kỳ 07 (3722 ms) | ✅ |  |
| PERF-04 | Tính lương < 10 s cho ~100 NV | ✅ |  |
| PAY-13 | Mọi dòng: Gross−BH−Thuế−Khấu trừ = Net; Net−Tạm ứng+Hoàn chi = Thực chi | ✅ |  |
| PAY-35 | NV001 kỳ 07: Gross 33.230.000, BH 3.360.000, TNCN 62.000 (tính tay) | ✅ |  |
| PAY-14 | Chi tiết dòng lương có items | ✅ |  |
| PAY-15 | NV xem dòng lương nội bộ -> 403 | ✅ |  |
| PAY-16 | Duyệt khi chưa đối soát -> 409 | ✅ |  |
| PAY-17 | Người tính tự đối soát -> 403 | ✅ |  |
| PAY-18 | Finance đối soát | ✅ |  |
| PAY-19 | HR (PREPARE) duyệt -> 403 | ✅ |  |
| PAY-20 | Khóa khi chưa duyệt -> 409 | ✅ |  |
| PAY-21 | Giám đốc duyệt khi chưa có quyết định xung đột -> 409 | ✅ |  |
| PAY-22 | Giám đốc tự ghi quyết định xung đột -> 403 | ✅ |  |
| PAY-23 | Ngày xác nhận ở tương lai -> 422 | ✅ |  |
| PAY-24 | HR ghi nhận quyết định xung đột | ✅ |  |
| PAY-25 | Giám đốc duyệt -> APPROVED | ✅ |  |
| PAY-26 | Tính lại kỳ đã duyệt -> 409 | ✅ |  |
| PAY-27 | Mở lại kỳ đã duyệt -> 409 | ✅ |  |
| PAY-28 | HR khóa kỳ -> 403 | ✅ |  |
| PAY-29 | Finance khóa kỳ -> LOCKED | ✅ |  |
| PAY-30 | Chi trả thiếu số chứng từ -> 422 | ✅ |  |
| PAY-31 | Ngày chi trả ở tương lai -> 422 | ✅ |  |
| PAY-32 | Ghi nhận chi trả -> PAID | ✅ |  |
| PAY-33 | Ghi chi trả lần 2 -> 409 | ✅ |  |
| PS-01 | Phiếu lương được sinh sau khi khóa | ✅ |  |
| PS-02 | NV009 thấy phiếu lương kỳ 07 | ✅ |  |
| PS-03 | Xem chi tiết phiếu lương | ✅ |  |
| PS-04 | Tải PDF phiếu lương | ✅ |  |
| PS-05 | NV khác xem phiếu lương -> 404 | ✅ |  |
| PS-06 | NV khác tải PDF -> 404 | ✅ |  |
| PS-07 | Admin xem phiếu lương -> 403/404 | ✅ |  |
| PADJ-01 | Adjustment cho kỳ chưa khóa -> 409 | ✅ |  |
| PADJ-02 | Adjustment số tiền 0 -> 422 | ✅ |  |
| PADJ-03 | Tạo adjustment truy lĩnh cho kỳ đã khóa | ✅ |  |
| PADJ-04 | Trùng sourceRef -> 409 | ✅ |  |
| PADJ-05 | Adjustment vượt 3 lần Gross kỳ gốc -> 422 | ✅ |  |
| PADJ-06 | Người tạo tự duyệt adjustment -> 403 | ✅ |  |
| PADJ-07 | Giám đốc duyệt adjustment | ✅ |  |
| PRM-01 | Employee xem tham số lương -> 403 | ✅ |  |
| PRM-02 | HR xem tham số | ✅ |  |
| PRM-05 | Sửa biểu thuế đang dùng cho kỳ đã khóa -> 409 | ✅ |  |
| RPT | /reports/payroll-fund?year=2026 -> 200 | ✅ |  |
| RPT | /reports/payroll-fund?year=2026 -> 403 | ✅ |  |
| RPT | /reports/headcount -> 200 | ✅ |  |
| RPT | /reports/headcount -> 403 | ✅ |  |
| RPT | /reports/ot-hours?year=2026 -> 200 | ✅ |  |
| RPT | /reports/ot-hours?year=1900 -> 422 | ✅ |  |
| RPT | /reports/payroll-fund/export?year=2026 -> 200 | ✅ |  |
| RPT | /reports/headcount/export -> 200 | ✅ |  |
| RPT | /dashboard/summary -> 200 | ✅ |  |
| RPT | /audit-logs?size=5 -> 200 | ✅ |  |
| RPT | /audit-logs?size=5 -> 403 | ✅ |  |
| RPT | /audit-logs?size=5 -> 200 | ✅ |  |
| RPT | /job-runs -> 200 | ✅ |  |
| RPT-ADM | Admin xem audit kỳ lương bị ẩn before/after | ✅ |  |

### Nhóm 5 – Thu nhập khác, doanh thu Sales (16 ca)

| Mã | Nội dung kiểm tra | KQ | Ghi chú |
|---|---|---|---|
| INC-01 | Employee tạo khoản thu nhập -> 403 | ✅ |  |
| INC-02 | Số tiền âm -> 422 | ✅ |  |
| INC-03 | Loại khoản sai -> 422 | ✅ |  |
| INC-04 | Khoản thu nhập kỳ đã khóa -> 409 | ✅ |  |
| INC-05 | Khấu trừ thiếu chứng từ -> 422 | ✅ |  |
| INC-06 | Khấu trừ phạt tiền (bị cấm BLLĐ Điều 127) -> 422 | ✅ |  |
| INC-07 | NV không tồn tại -> 404/422 | ✅ |  |
| INC-08 | Năm 1900 -> 422 | ✅ |  |
| INC-09 | Số tiền cực lớn 10^15 -> 422 | ✅ |  |
| INC-10 | HR tự tạo khoản thưởng cho chính mình bị chặn | ✅ |  |
| INC-11 | Xác nhận khi chưa phân loại thuế -> 422 | ✅ |  |
| INC-12 | Người tạo tự xác nhận -> 403 | ✅ |  |
| INC-13 | Giám đốc (APPROVE) xác nhận khoản | ✅ |  |
| INC-14 | Employee chỉ thấy khoản của mình | ✅ |  |
| INC-15 | Admin xem khoản thu nhập -> 403 | ✅ |  |
| INC-16 | Doanh thu cho NV không phải Sales -> 422 NOT_SALES_OWNER | ✅ |  |

### Nhóm 6 – Toàn vẹn CSDL, bảo mật HTTP, file Excel (143 ca)

| Mã | Nội dung kiểm tra | KQ | Ghi chú |
|---|---|---|---|
| DB-01 | audit_log: UPDATE bị trigger chặn (chỉ ghi thêm) | ✅ |  |
| DB-02 | audit_log: DELETE bị trigger chặn | ✅ |  |
| DB-03 | approval_log: UPDATE bị chặn | ✅ |  |
| DB-04 | payslip (phiếu lương đã phát hành): UPDATE bị chặn | ✅ |  |
| DB-05 | payslip: DELETE bị chặn | ✅ |  |
| DB-06 | payroll_line của kỳ đã khóa: UPDATE bị chặn | ✅ |  |
| DB-07 | payroll_line của kỳ đã khóa: DELETE bị chặn | ✅ |  |
| DB-08 | payroll_line_item của kỳ đã khóa: UPDATE bị chặn | ✅ |  |
| DB-09 | payroll_period LOCKED: không thể hạ trạng thái bằng SQL | ✅ |  |
| DB-10 | payroll_period LOCKED: DELETE bị chặn | ✅ |  |
| DB-11 | snapshot dữ liệu nguồn lương: UPDATE bị chặn (bất biến) | ✅ |  |
| DB-12 | Thêm ngày lễ vào tháng đã khóa bằng SQL bị chặn hoặc ghi nhận (kiểm tra ràng buộc) | ✅ |  |
| DB-20 | Không có nhân viên thiếu phòng ban/chức danh | ✅ |  |
| DB-21 | Email nhân viên không trùng (không phân biệt hoa/thường) | ✅ |  |
| DB-22 | Email tài khoản không trùng (không phân biệt hoa/thường) | ✅ |  |
| DB-23 | Mật khẩu tài khoản đều là băm bcrypt (không lưu rõ) | ✅ |  |
| DB-24 | Mỗi nhân viên ≤ 1 mức lương đang mở (effective_to NULL) | ✅ |  |
| DB-25 | Nhân viên đang làm việc đều có lương cơ bản hiện hành | ✅ |  |
| DB-26 | Không có hai hợp đồng DRAFT/ACTIVE chồng thời gian của cùng nhân viên | ✅ |  |
| DB-27 | Nhân viên đang làm việc đều có hợp đồng ACTIVE | ✅ |  |
| DB-28 | Không có lương cơ bản FULL_TIME thấp hơn lương tối thiểu vùng | ✅ |  |
| DB-29 | Mỗi nhân viên có đúng 1 lịch làm việc đang mở | ✅ |  |
| DB-30 | Mỗi nhân viên đang làm việc có tuyến duyệt (trừ Giám đốc không cấp trên) | ✅ |  |
| DB-31 | Không ai là người duyệt chính của chính mình | ✅ |  |
| DB-32 | Mỗi nhân viên ≤ 1 bản ghi công/ngày | ✅ |  |
| DB-33 | Không có bản ghi công trước ngày vào làm | ✅ |  |
| DB-34 | Giờ check-out luôn sau check-in | ✅ |  |
| DB-35 | Giờ làm thực tế không vượt giờ theo lịch + 0 | ✅ |  |
| DB-36 | Số dư phép không âm (còn lại = đầu kỳ + phát sinh + điều chỉnh − đã dùng ≥ 0) | ✅ |  |
| DB-37 | Số ngày phép đã dùng khớp tổng các đơn đã duyệt trừ phép năm | ✅ |  |
| DB-38 | Đơn nghỉ ngày kết thúc ≥ ngày bắt đầu | ✅ |  |
| DB-39 | Đơn nghỉ đã duyệt không có hai đơn trùng ngày cùng nhân viên | ✅ |  |
| DB-40 | Đăng ký OT đã duyệt: phút duyệt ≤ phút đăng ký | ✅ |  |
| DB-41 | Mỗi nhân viên ≤ 1 đăng ký OT/lịch | ✅ |  |
| DB-42 | Mỗi tháng chỉ có tối đa một kỳ lương | ✅ |  |
| DB-43 | Kỳ LOCKED đều đã chốt công và có người khóa | ✅ |  |
| DB-44 | Kỳ APPROVED/LOCKED đều đã đối soát bởi người khác người tính | ✅ |  |
| DB-45 | Người duyệt lương khác người tính lương (tách nhiệm vụ) | ✅ |  |
| DB-46 | Mỗi dòng lương: Gross = lương + phụ cấp + OT + hoa hồng + KPI + thưởng + bổ sung + điều chỉnh | ✅ |  |
| DB-47 | Mỗi dòng lương: BH tổng = BHXH + BHYT + BHTN | ✅ |  |
| DB-48 | Mỗi dòng lương: Net = Gross − BH − Thuế − Khấu trừ + Điều chỉnh net | ✅ |  |
| DB-49 | Mỗi dòng lương: Thực chi = Net − Tạm ứng + Hoàn chi | ✅ |  |
| DB-50 | Không có số tiền âm ở Gross, bảo hiểm, thuế (kỳ thường) | ✅ |  |
| DB-51 | Thuế TNCN = 0 khi thu nhập tính thuế = 0 (phương pháp lũy tiến) | ✅ |  |
| DB-52 | Số dòng lương kỳ LOCKED = số phiếu lương đã phát hành | ✅ |  |
| DB-53 | Không có dòng lương trùng (kỳ, nhân viên) | ✅ |  |
| DB-54 | Không dòng lương NEEDS_REVIEW trong kỳ đã duyệt/khóa | ✅ |  |
| DB-55 | Tổng các mục dòng lương (SALARY_ATTENDANCE) khớp cột lương theo công | ✅ |  |
| DB-56 | Mỗi tài khoản KIOSK gắn đúng một điểm chấm công đang hoạt động hoặc đã khóa | ✅ |  |
| DB-57 | Tài khoản không phải KIOSK không gắn điểm chấm công | ✅ |  |
| DB-58 | Admin và KIOSK không gắn hồ sơ nhân viên; vai trò khác phải gắn | ✅ |  |
| DB-59 | Admin không giữ grant payroll còn hiệu lực | ✅ |  |
| DB-60 | Không tài khoản nào giữ đồng thời PREPARE và APPROVE còn hiệu lực | ✅ |  |
| DB-61 | Không có mã QR cá nhân đã dùng mà thiếu bản ghi công | ✅ |  |
| DB-62 | Ảnh minh chứng chấm công đều gắn một nhân viên tồn tại và có kích thước | ✅ |  |
| DB-63 | Người phụ thuộc đã xác minh đều có mã hồ sơ | ✅ |  |
| DB-64 | Hồ sơ thuế cam kết 08 đều có hồ sơ cam kết | ✅ |  |
| DB-65 | Mỗi nhân viên ≤ 1 hồ sơ thuế và bảo hiểm đang mở | ✅ |  |
| DB-66 | Biểu thuế lũy tiến liên tục, bậc cuối không có trần | ✅ |  |
| DB-67 | Trạng thái tham số lương chỉ thuộc CONFIRMED / VERIFIED_SIM / NEEDS_REVIEW | ✅ |  |
| DB-68 | Số bản ghi nhật ký kiểm toán có actor khi thao tác ghi (trừ job hệ thống) | ✅ |  |
| DB-69 | Thông báo đều gắn tài khoản người nhận hợp lệ | ✅ |  |
| DB-70 | Mã nhân viên đúng định dạng NV + số | ✅ |  |
| SEC-10 | Tài liệu OpenAPI mặc định tắt (404/401/403) | ✅ |  |
| SEC-11 | Swagger UI mặc định tắt | ✅ |  |
| SEC-12 | /actuator/env không truy cập được | ✅ |  |
| SEC-12 | /actuator/beans không truy cập được | ✅ |  |
| SEC-12 | /actuator/heapdump không truy cập được | ✅ |  |
| SEC-12 | /actuator/metrics không truy cập được | ✅ |  |
| SEC-12 | /actuator/loggers không truy cập được | ✅ |  |
| SEC-12 | /actuator/mappings không truy cập được | ✅ |  |
| SEC-12 | /actuator/configprops không truy cập được | ✅ |  |
| SEC-13 | health công khai chỉ trả trạng thái (không lộ chi tiết) | ✅ |  |
| SEC-14 | Không token -> 401 với thân lỗi JSON chuẩn | ✅ |  |
| SEC-15 | Lỗi không lộ stack trace/tên lớp Java | ✅ |  |
| SEC-16 | SQL injection trong tham số q (DROP TABLE) vô hiệu | ✅ |  |
| SEC-17 | SQL injection trong audit-logs?action vô hiệu | ✅ |  |
| SEC-18 | SQL injection kiểu pg_sleep không gây trễ | ✅ |  |
| SEC-19 | Id chứa SQL -> 422 | ✅ |  |
| SEC-20 | Path traversal -> không lộ file (4xx) | ✅ |  |
| SEC-21 | Path traversal sang actuator không thành công | ✅ |  |
| SEC-22 | Body 2MB mật khẩu không làm sập server (4xx/401) | ✅ |  |
| SEC-23 | Backend vẫn phục vụ sau body lớn | ✅ |  |
| SEC-24 | Trường thừa trong JSON không gây lỗi 500 | ✅ |  |
| SEC-25 | Body JSON là mảng -> 422 | ✅ |  |
| SEC-26 | Body null -> 4xx (không 500) | ✅ |  |
| SEC-27 | size không phải số -> 422 | ✅ |  |
| SEC-28 | page tràn số -> 4xx (không 500) | ✅ |  |
| SEC-29 | size thông báo bị chặn trần 100 | ✅ |  |
| SEC-30 | size audit bị chặn trần 200 | ✅ |  |
| SEC-31 | Từ khóa tìm kiếm 5000 ký tự không lỗi 500 | ✅ |  |
| SEC-32 | CORS cho origin hợp lệ (localhost:3000) | ✅ |  |
| SEC-33 | CORS từ chối origin lạ | ✅ |  |
| SEC-34 | Băm mật khẩu không xuất hiện trong /auth/me và /accounts | ✅ |  |
| SEC-35 | Hồ sơ nhân viên không trả mật khẩu/băm/token | ✅ |  |
| SEC-36 | Danh sách tài khoản không lộ token_version/băm | ✅ |  |
| SEC-40 | Frontend có header x-frame-options | ✅ |  |
| SEC-40 | Frontend có header x-content-type-options | ✅ |  |
| SEC-40 | Frontend có header content-security-policy | ✅ |  |
| SEC-40 | Frontend có header referrer-policy | ✅ |  |
| SEC-40 | Frontend có header permissions-policy | ✅ |  |
| SEC-41 | Frontend không lộ phiên bản nginx | ✅ |  |
| SEC-42 | Tệp tĩnh không tồn tại -> 404 (không trả index.html cho /assets) | ✅ |  |
| SEC-43 | Frontend proxy /api tới backend | ✅ |  |
| SEC-44 | Không truy cập được /.env qua web | ✅ |  |
| SEC-45 | Không lộ /.git qua web | ✅ |  |
| XLS-01 | Bảng lương: phản hồi là .xlsx hợp lệ (zip, đúng content-type) | ✅ |  |
| XLS-02 | Gói xlsx có đủ phần bắt buộc (workbook, styles, sheet1, rels) | ✅ |  |
| XLS-03 | Có tiêu đề công ty, tên bảng lương, kỳ công | ✅ |  |
| XLS-04 | Có cột "Mã NV" | ✅ |  |
| XLS-04 | Có cột "Họ và tên" | ✅ |  |
| XLS-04 | Có cột "Lương theo công" | ✅ |  |
| XLS-04 | Có cột "TỔNG THU NHẬP (GROSS)" | ✅ |  |
| XLS-04 | Có cột "BHXH (8%)" | ✅ |  |
| XLS-04 | Có cột "Thuế TNCN phải nộp" | ✅ |  |
| XLS-04 | Có cột "THỰC NHẬN (NET)" | ✅ |  |
| XLS-04 | Có cột "THỰC CHI" | ✅ |  |
| XLS-05 | Số dòng dữ liệu = số dòng lương (100) | ✅ |  |
| XLS-06 | Tổng Thực chi trong file = tổng từ API | ✅ |  |
| XLS-07 | Tổng Gross trong file = tổng từ API | ✅ |  |
| XLS-08 | Từng nhân viên: Gross và Thực chi khớp API | ✅ |  |
| XLS-09 | Có dòng TỔNG CỘNG với giá trị tính sẵn đúng | ✅ |  |
| XLS-10 | Dòng tổng dùng công thức SUM | ✅ |  |
| XLS-11 | Có sheet tổng hợp theo phòng ban | ✅ |  |
| XLS-12 | Sheet phòng ban: tổng số nhân viên = số dòng lương | ✅ |  |
| XLS-13 | Sheet phòng ban: tổng thực chi = tổng API | ✅ |  |
| XLS-14 | Có ô gộp (tiêu đề nhóm) và cố định dòng tiêu đề | ✅ |  |
| XLS-15 | Tiếng Việt có dấu hiển thị nguyên vẹn (không mojibake) | ✅ |  |
| XLS-16 | Số tiền là số (không phải chuỗi) để Excel tính được | ✅ |  |
| XLS-17 | Manager không có grant không xuất được bảng lương (403) | ✅ |  |
| XLS-18 | Employee không xuất được bảng lương (403) | ✅ |  |
| XLS-19 | Admin không xuất được bảng lương (403) | ✅ |  |
| XLS-20 | Kỳ không tồn tại -> 403/404 | ✅ |  |
| XLS-21 | Không đăng nhập -> 401 | ✅ |  |
| XLS-22 | CSV rút gọn vẫn dùng được và có BOM | ✅ |  |
| XLS-23 | Báo cáo nhân sự xuất .xlsx hợp lệ có tiêu đề và dữ liệu | ✅ |  |
| XLS-23 | Báo cáo giờ OT xuất .xlsx hợp lệ có tiêu đề và dữ liệu | ✅ |  |
| XLS-23 | Báo cáo quỹ lương xuất .xlsx hợp lệ có tiêu đề và dữ liệu | ✅ |  |
| XLS-24 | Employee không xuất báo cáo OT (403) | ✅ |  |
| XLS-25 | Manager thường không xuất báo cáo quỹ lương (403) | ✅ |  |
| XLS-26 | Admin không xuất báo cáo quỹ lương (403) | ✅ |  |
| XLS-27 | Mỗi lần xuất bảng lương đều ghi nhật ký kiểm toán | ✅ |  |
| DB-72 | Ghi nhận nghiệp vụ: 9 tham số còn NEEDS_REVIEW (giới hạn OT, lương tối thiểu vùng II–IV, thuế 10%, không cư trú) cần HR/Finance xác nhận trước khi dùng thật | ✅ | 9 tham số - không phải lỗi phần mềm |

### Nhóm 7 – Luồng sâu, đồng thời, vòng đời nhân sự, kiosk, doanh thu, danh mục, tham số/thuế (338 ca)

| Mã | Nội dung kiểm tra | KQ | Ghi chú |
|---|---|---|---|
| CON-01 | Hai request duyệt đồng thời một đơn nghỉ: đúng 1 thành công, 1 bị 409 | ✅ |  |
| CON-02 | 5 request tạo cùng một mã nhân viên: đúng 1 thành công (201), còn lại 409 | ✅ |  |
| CON-03 | Gửi đồng thời 2 đơn nghỉ trùng ngày: không để cả hai cùng PENDING | ✅ |  |
| CON-04 | 4 request đăng ký cùng một lịch OT: đúng 1 thành công | ✅ |  |
| CON-05 | Hai lần điều chỉnh trừ phép đồng thời không làm số dư âm | ✅ |  |
| CON-06 | Quét đồng thời cùng một mã QR: đúng 1 lần được chấp nhận | ✅ |  |
| CON-07 | 20 lượt đăng nhập đồng thời đều thành công | ✅ |  |
| CON-08 | Tạo adjustment cùng sourceRef đồng thời: chỉ 1 bản ghi | ✅ |  |
| CON-09 | Chốt công kỳ chưa kết thúc: mọi request đều bị từ chối nhất quán (không 500) | ✅ |  |
| CON-10 | 20 request đọc danh sách nhân viên đồng thời đều 200 | ✅ |  |
| LV-01 | Tạo đơn nháp (DRAFT) không gửi | ✅ |  |
| LV-02 | Sửa đơn nháp: tính lại số ngày (2 ngày) | ✅ |  |
| LV-03 | Gửi đơn nháp -> PENDING, có người duyệt chính | ✅ |  |
| LV-04 | Sửa đơn đã gửi (PENDING) -> 409 | ✅ |  |
| LV-05 | Gửi lại đơn đã gửi -> 409 | ✅ |  |
| LV-06 | Nhật ký duyệt ghi tạo/gửi | ✅ |  |
| LV-07 | Lead từ chối có lý do -> REJECTED | ✅ |  |
| LV-08 | Đơn bị từ chối không trừ quỹ phép | ✅ |  |
| LV-09 | Duyệt đơn đã bị từ chối -> 409 | ✅ |  |
| LV-10 | Hủy đơn đã bị từ chối -> 409 | ✅ |  |
| LV-11 | Nhân viên nhận thông báo kết quả duyệt | ✅ |  |
| LV-12 | Đơn phép năm PENDING được tính vào "đang chờ duyệt" | ✅ |  |
| LV-13 | Hủy đơn PENDING trả lại số ngày chờ duyệt | ✅ |  |
| LV-14 | Nghỉ sáng: 0,4375 ngày (210/480 phút) | ✅ |  |
| LV-15 | Nghỉ chiều cùng ngày với nghỉ sáng được phép (không trùng ca) | ✅ |  |
| LV-16 | Nghỉ theo giờ trùng ca đã xin nghỉ -> LEAVE_OVERLAP | ✅ |  |
| LV-17 | Nghỉ theo giờ 14–16h = 120 phút | ✅ |  |
| LV-18 | Hai khoảng giờ chồng nhau cùng ngày -> LEAVE_OVERLAP | ✅ |  |
| LV-19 | Hai khoảng giờ liền kề không chồng (16–17h) được phép | ✅ |  |
| LV-20 | Nghỉ theo giờ rơi vào giờ nghỉ trưa -> không có giờ làm (422) | ✅ |  |
| LV-21 | Nghỉ theo giờ nhiều ngày -> 422 | ✅ |  |
| LV-22 | Nghỉ nửa ngày nhiều ngày -> 422 | ✅ |  |
| LV-23 | Đơn qua năm: bỏ T7/CN và ngày lễ 01/01/2027 (30/12, 31/12, 04/01, 05/01 = 4 ngày) | ✅ |  |
| LV-24 | Nghỉ không lương không trừ quỹ phép năm | ✅ |  |
| LV-25 | Duyệt nghỉ không lương: usedDays không đổi | ✅ |  |
| LV-26 | Nghỉ ốm có minh chứng được gửi | ✅ |  |
| LV-27 | Nghỉ việc riêng hưởng lương thiếu minh chứng -> EVIDENCE_REQUIRED | ✅ |  |
| LV-28 | Employee xem tất cả đơn nghỉ -> 403 | ✅ |  |
| LV-29 | Manager xem đơn của team | ✅ |  |
| LV-30 | HR lọc theo trạng thái PENDING | ✅ |  |
| LV-31 | Employee không thuộc tuyến duyệt có hộp duyệt rỗng | ✅ |  |
| LV-32 | Người dự phòng không thấy đơn khi người chính còn khả dụng | ✅ |  |
| LV-33 | Từ chối yêu cầu hủy: đơn gốc vẫn APPROVED | ✅ |  |
| LV-34 | Gửi yêu cầu hủy thứ hai khi đang có yêu cầu hủy chờ duyệt -> 409 | ✅ |  |
| LV-35 | Điều chỉnh 0 ngày -> 422 | ✅ |  |
| LV-36 | Điều chỉnh > 60 ngày -> 422 | ✅ |  |
| LV-37 | Điều chỉnh năm 1999 -> 422 | ✅ |  |
| LV-38 | HR cộng 2 ngày phép: có lịch sử giao dịch | ✅ |  |
| LV-39 | Employee tự cộng phép -> 403 | ✅ |  |
| LV-40 | Điều chỉnh phép nhân viên không tồn tại -> 404/422 | ✅ |  |
| LV-41 | Xem quỹ phép năm sau (2027) có dữ liệu | ✅ |  |
| LV-42 | Xem quỹ phép năm 1990 không lỗi | ✅ |  |
| LV-43 | HR xem quỹ phép toàn công ty | ✅ |  |
| LV-44 | Danh mục loại nghỉ có 5 loại | ✅ |  |
| LV-45 | Nhân viên khai báo vắng thay người khác -> 403 | ✅ |  |
| LV-46 | Khai báo vắng ngày kết thúc trước ngày bắt đầu -> 422 | ✅ |  |
| LV-47 | Người dự phòng duyệt khi người chính còn khả dụng -> 403 | ✅ |  |
| LV-48 | Người duyệt tự khai báo vắng mặt | ✅ |  |
| LV-49 | Người dự phòng duyệt thiếu lý do duyệt thay -> 422 | ✅ |  |
| LV-50 | Người dự phòng duyệt thay khi người chính vắng, ghi cờ usedBackup | ✅ |  |
| LV-51 | Nhật ký ghi lại việc duyệt thay (used_backup) | ✅ |  |
| LV-52 | HR xem danh sách vắng mặt | ✅ |  |
| LV-53 | Employee chỉ thấy khai báo của chính mình | ✅ |  |
| OT-60 | Lịch OT ngày nghỉ (T7) có dayType WEEKLY_OFF | ✅ |  |
| OT-61 | NV được mời chưa thấy lịch DRAFT | ✅ |  |
| OT-62 | Công bố lại lịch đã công bố -> 409 | ✅ |  |
| OT-63 | NV được mời thấy lịch đã công bố | ✅ |  |
| OT-64 | NV không được mời không thấy lịch | ✅ |  |
| OT-65 | Đăng ký một phần khung giờ (18–20h = 120 phút) | ✅ |  |
| OT-66 | Lead thấy đăng ký trong hộp duyệt | ✅ |  |
| OT-67 | Người dự phòng chưa thấy đăng ký khi Lead còn khả dụng | ✅ |  |
| OT-68 | Từ chối OT không lý do -> 422 | ✅ |  |
| OT-69 | Duyệt 0 phút -> 422 | ✅ |  |
| OT-70 | Duyệt giảm còn 60/120 phút | ✅ |  |
| OT-71 | Duyệt lại đăng ký đã duyệt -> 409 | ✅ |  |
| OT-72 | Xác nhận giờ thực tế trước ngày OT -> 422 | ✅ |  |
| OT-73 | Người làm OT tự xác nhận giờ của mình -> 403 | ✅ |  |
| OT-74 | Employee xác nhận giờ OT của người khác -> 403 | ✅ |  |
| OT-75 | Giờ thực tế khác ngày OT -> 422 | ✅ |  |
| OT-76 | Giờ kết thúc trước giờ bắt đầu -> 422 | ✅ |  |
| OT-77 | Trạng thái giờ thực tế không hợp lệ -> 422 | ✅ |  |
| OT-78 | Làm 90 phút nhưng chỉ duyệt 60: chỉ trả 60 phút (phần vượt chưa có minh chứng) | ✅ |  |
| OT-79 | Có xác nhận + minh chứng phần vượt: trả 90 phút | ✅ |  |
| OT-80 | Manager không đối chiếu HR -> 403 | ✅ |  |
| OT-81 | HR đối chiếu giờ OT | ✅ |  |
| OT-82 | Hủy đăng ký đã xác nhận giờ thực tế -> 409 | ✅ |  |
| OT-83 | Đổi sang "không thực hiện": payableMinutes = 0 | ✅ |  |
| OT-84 | Hủy lịch đã có giờ thực tế -> 409 | ✅ |  |
| OT-85 | Đóng lịch đã công bố | ✅ |  |
| OT-86 | Đăng ký lịch đã đóng -> 409 | ✅ |  |
| OT-87 | Công bố lịch đã đóng -> 409 | ✅ |  |
| OT-88 | Employee xem toàn bộ đăng ký OT -> 403 | ✅ |  |
| OT-89 | NV xem đăng ký của mình có payableMinutes | ✅ |  |
| OT-90 | HR lập lịch OT cho nhân viên bất kỳ | ✅ |  |
| OT-91 | Manager không công bố lịch của người khác -> 404 | ✅ |  |
| OT-92 | Manager mời cấp trên (Giám đốc) -> 403 | ✅ |  |
| OT-93 | Đăng ký đủ 10 ca × 4h = 40h trong tháng được chấp nhận | ✅ |  |
| OT-94 | Ca thứ 41 giờ trong tháng bị chặn OT_LIMIT_MONTH | ✅ |  |
| OT-95 | OT ngoài lịch tháng khác (11/2026) không bị tính vào giới hạn tháng 12 | ✅ |  |
| OT-96 | Employee ghi OT ngoài lịch cho người khác -> 403 | ✅ |  |
| OT-97 | Manager ghi OT ngoài lịch hộ nhân viên thuộc team | ✅ |  |
| OT-98 | Người tạo (Lead) tự xác minh OT mình ghi -> 403 | ✅ |  |
| OT-99 | HR xác minh OT ngoài lịch do Lead ghi | ✅ |  |
| OT-100 | Xác minh lại -> 409 | ✅ |  |
| OT-101 | Giờ OT không tròn phút (có giây) -> 422 | ✅ |  |
| OT-102 | OT ngoài lịch kết thúc trước bắt đầu -> 422 | ✅ |  |
| OT-103 | OT ngoài lịch thiếu mô tả -> 422 | ✅ |  |
| OT-104 | Employee chỉ thấy OT ngoài lịch của mình | ✅ |  |
| OT-105 | Admin xem OT ngoài lịch -> 403 | ✅ |  |
| OT-106 | Báo cáo giờ OT theo tháng | ✅ |  |
| LC-01 | Onboard đủ hồ sơ rồi kích hoạt -> ACTIVE | ✅ |  |
| LC-02 | onboarding-check báo ready = true sau khi đủ hồ sơ | ✅ |  |
| LC-03 | Kích hoạt lại nhân viên ACTIVE -> 409 | ✅ |  |
| LC-04 | Nhân viên mới vào làm 02/11 có quỹ phép 2 ngày (tháng 11 + 12) | ✅ |  |
| LC-05 | Tài khoản mới đăng nhập, đổi MK xong dùng được | ✅ |  |
| LC-06 | NV ACTIVE lấy được QR chấm công | ✅ |  |
| LC-07 | NV mới không xem được danh sách nhân sự (403) | ✅ |  |
| LC-08 | HR sửa họ tên với version đúng | ✅ |  |
| LC-09 | Sửa với version cũ -> 409 VERSION_CONFLICT | ✅ |  |
| LC-10 | Sửa không nêu lý do -> 422 | ✅ |  |
| LC-11 | Sửa CCCD sai định dạng -> 422 | ✅ |  |
| LC-12 | Bổ sung SĐT, STK, CCCD hợp lệ | ✅ |  |
| LC-13 | Manager (team) xem hồ sơ BASIC: ẩn CCCD/STK | ✅ |  |
| LC-14 | Admin xem hồ sơ MINIMAL: ẩn SĐT/ngày vào làm | ✅ |  |
| LC-15 | Nhật ký audit không chứa số CCCD/STK nguyên văn (che bằng ***) | ✅ |  |
| LC-16 | Tăng lương hiệu lực 01/12: đóng bản ghi cũ ngày 30/11 | ✅ |  |
| LC-17 | Bản ghi lương cũ có effective_to = 30/11/2026 | ✅ |  |
| LC-18 | Thêm lương trùng ngày hiệu lực -> 409 | ✅ |  |
| LC-19 | Lương có phần thập phân (VND) không gây lỗi 500 | ✅ |  |
| LC-20 | Điều chuyển phòng ban (hiệu lực tương lai) được ghi nhận | ✅ |  |
| LC-21 | Điều chuyển tương lai chưa áp vào hồ sơ hiện tại | ✅ |  |
| LC-22 | Job nền hằng ngày đã chạy khi khởi động (job_run_log) | ✅ |  |
| LC-23 | Thêm phụ cấp gửi xe | ✅ |  |
| LC-24 | Kết thúc phụ cấp trước ngày bắt đầu -> 422 | ✅ |  |
| LC-25 | Kết thúc phụ cấp ngày hợp lệ | ✅ |  |
| LC-26 | Thêm người phụ thuộc đã xác minh có giấy tờ | ✅ |  |
| LC-27 | Sửa người phụ thuộc validTo < validFrom -> 422 | ✅ |  |
| LC-28 | Đã xác minh mà xóa mã giấy tờ -> 422 | ✅ |  |
| LC-29 | Đổi lịch làm việc sang ca sáng | ✅ |  |
| LC-30 | Lịch làm việc không tồn tại -> 422 | ✅ |  |
| LC-31 | Gia hạn lần 1 (HĐ xác định thời hạn thứ 2) | ✅ |  |
| LC-32 | HĐ cũ chuyển EXPIRED khi gia hạn | ✅ |  |
| LC-33 | Gia hạn lần 3 phải là không xác định thời hạn (INDEFINITE_REQUIRED) | ✅ |  |
| LC-34 | Gia hạn bằng hợp đồng không xác định thời hạn được chấp nhận | ✅ |  |
| LC-35 | Chấm dứt HĐ trước ngày bắt đầu -> 422 | ✅ |  |
| LC-36 | Chấm dứt HĐ đã EXPIRED -> 409 | ✅ |  |
| LC-37 | Gia hạn HĐ chưa tới hạn (DRAFT) -> 409 | ✅ |  |
| LC-38 | Nghỉ việc hôm nay: chuyển TERMINATED ngay | ✅ |  |
| LC-39 | Token của người đã nghỉ việc bị vô hiệu ngay (401) | ✅ |  |
| LC-40 | Người đã nghỉ việc không đăng nhập được | ✅ |  |
| LC-41 | Cho nghỉ việc lần hai -> 409 | ✅ |  |
| LC-42 | Tạo hợp đồng cho người đã nghỉ việc -> 409 | ✅ |  |
| LC-43 | Đề nghị cấp tài khoản cho người đã nghỉ -> 404 | ✅ |  |
| LC-44 | Mời OT người đã nghỉ việc -> 403/422 | ✅ |  |
| LC-45 | Nghỉ việc 20/12: nhân viên vẫn ACTIVE đến ngày đó | ✅ |  |
| LC-46 | Đơn nghỉ chờ duyệt sau ngày nghỉ việc tự hủy | ✅ |  |
| LC-47 | Vẫn đăng nhập được trước ngày nghỉ việc | ✅ |  |
| LC-48 | Đến ngày nghỉ việc: mất quyền truy cập ngay (không cần chờ job) | ✅ |  |
| LC-49 | Đổi role tài khoản của người đã nghỉ việc vẫn được ghi nhận (hoặc bị chặn) không lỗi 500 | ✅ |  |
| LC-50 | Đổi role nhân viên thành ADMIN -> 422 | ✅ |  |
| LC-51 | Đổi role Employee -> Manager, token cũ bị thu hồi | ✅ |  |
| LC-52 | Đăng nhập bằng MK tạm sau reset, buộc đổi MK | ✅ |  |
| LC-53 | Đổi lại về mật khẩu cũ (đã dùng gần đây) -> 422 PASSWORD_REUSED | ✅ |  |
| LC-54 | Đổi sang MK mới hoàn toàn | ✅ |  |
| LC-55 | MK dưới 10 ký tự -> PASSWORD_POLICY | ✅ |  |
| LC-56 | Chính sách MK: thiếu chữ hoa -> bị từ chối (4xx) | ✅ |  |
| LC-56 | Chính sách MK: thiếu chữ thường -> bị từ chối (4xx) | ✅ |  |
| LC-56 | Chính sách MK: thiếu số và ký tự đặc biệt -> bị từ chối (4xx) | ✅ |  |
| LC-56 | Chính sách MK: thiếu ký tự đặc biệt -> bị từ chối (4xx) | ✅ |  |
| LC-57 | Tạo phòng ban mới | ✅ |  |
| LC-58 | Ngừng phòng ban rỗng nhân sự | ✅ |  |
| LC-59 | Sửa phòng ban không tồn tại -> 404 | ✅ |  |
| LC-60 | Mọi người dùng đăng nhập xem được danh sách phòng ban | ✅ |  |
| KX-01 | NV đang ONBOARDING không lấy được QR chấm công (409) | ✅ |  |
| KX-02 | Quét QR hợp lệ trả CHECK_IN, hạn gửi ảnh 30 giây | ✅ |  |
| KX-03 | Gửi ảnh PNG hợp lệ -> ghi công | ✅ |  |
| KX-04 | Quét lại ngay sau check-in -> TOO_SOON_TO_CHECK_OUT | ✅ |  |
| KX-05 | Sau đủ khoảng cách tối thiểu: quét lần hai là CHECK_OUT | ✅ |  |
| KX-06 | Ảnh JPEG khai báo image/png (không khớp) -> 422 PHOTO_INVALID | ✅ |  |
| KX-07 | Định dạng gif -> 422 | ✅ |  |
| KX-08 | Base64 hỏng -> 422 | ✅ |  |
| KX-09 | Ảnh dạng data-URL (tiền tố data:) được chấp nhận | ✅ |  |
| KX-10 | Đã check-in và check-out hôm nay: quét tiếp -> ALREADY_CHECKED_OUT | ✅ |  |
| KX-11 | Bản ghi công hôm nay: có ảnh vào/ra và điểm chấm công | ✅ |  |
| KX-12 | Xem ảnh check-out của chính mình (PNG/JPEG) | ✅ |  |
| KX-13 | Manager xem ảnh minh chứng nhân viên team | ✅ |  |
| KX-14 | NV khác xem ảnh -> 404 | ✅ |  |
| KX-15 | Gửi ảnh cho phiên quét không tồn tại -> 422 SCAN_EXPIRED | ✅ |  |
| KX-16 | Quét không có qrPayload -> 4xx | ✅ |  |
| KX-17 | QR dài bất thường -> QR_INVALID (không 500) | ✅ |  |
| KX-18 | QR chứa SQL injection -> QR_INVALID | ✅ |  |
| KX-19 | Mọi người dùng xem danh sách điểm chấm công | ✅ |  |
| KX-20 | Trùng mã điểm chấm công -> 409 | ✅ |  |
| KX-21 | HR tạo điểm chấm công mới | ✅ |  |
| KX-22 | Admin tạo tài khoản KIOSK gắn điểm mới | ✅ |  |
| KX-23 | Máy quầy khác gửi ảnh cho phiên quét của máy này -> 403 | ✅ |  |
| KX-24 | Máy đúng hoàn tất phiên quét | ✅ |  |
| KX-25 | HR ngừng điểm chấm công | ✅ |  |
| KX-26 | Máy quầy của điểm đã ngừng bị từ chối (409) | ✅ |  |
| KX-27 | Tạo KIOSK gắn điểm đã ngừng -> 409 | ✅ |  |
| KX-28 | Máy quầy chính vẫn hoạt động bình thường | ✅ |  |
| KX-29 | Khóa tài khoản KIOSK: token bị thu hồi (401) | ✅ |  |
| KX-30 | HR lọc danh sách công cần rà soát | ✅ |  |
| KX-31 | Xác nhận công thiếu check-out -> 422 CANNOT_CONFIRM_INCOMPLETE | ✅ |  |
| KX-32 | Xác nhận bản ghi công không tồn tại -> 404 | ✅ |  |
| KX-33 | Đánh vắng danh sách ngày rỗng -> 422 | ✅ |  |
| KX-34 | Employee đánh vắng người khác -> 403 | ✅ |  |
| KX-35 | HR xem đơn điều chỉnh công chờ duyệt | ✅ |  |
| KX-36 | Điều chỉnh công loại công tác (không cần giờ vào/ra) | ✅ |  |
| KX-37 | Lead duyệt: công ngày đó = đủ giờ theo lịch (CONFIRMED) | ✅ |  |
| KX-38 | Bản ghi công sau điều chỉnh có workedMinutes = scheduledMinutes | ✅ |  |
| KX-39 | Lead từ chối điều chỉnh có lý do | ✅ |  |
| KX-40 | HR tạo điều chỉnh hộ nhân viên | ✅ |  |
| KX-41 | HR (người tạo) tự duyệt điều chỉnh mình tạo -> 403 | ✅ |  |
| KX-42 | Bảng công tháng: tổng giờ, đi muộn, vấn đề chặn chốt công | ✅ |  |
| KX-43 | Bảng công tháng trước ngày vào làm không lỗi | ✅ |  |
| KX-44 | Manager xem rà soát công của team | ✅ |  |
| KX-45 | Employee xem rà soát công -> 403 | ✅ |  |
| SA-01 | Sales thiếu ngày nghiệm thu: tạo nháp được | ✅ |  |
| SA-02 | Sales tự xác nhận doanh thu của mình -> 403 | ✅ |  |
| SA-03 | Sales Manager xác nhận nhưng thiếu ngày nghiệm thu -> 422 | ✅ |  |
| SA-04 | Finance xác nhận tiền khi chưa xác nhận Sales owner -> 409/422 | ✅ |  |
| SA-05 | Sales Manager xác nhận Sales owner | ✅ |  |
| SA-06 | Sales Manager xác nhận tiền thực nhận -> 403 (chỉ Finance) | ✅ |  |
| SA-07 | Finance xác nhận tiền thực nhận | ✅ |  |
| SA-08 | Từ chối khoản doanh thu đã chốt -> 409 | ✅ |  |
| SA-09 | Doanh thu đủ điều kiện vượt tiền thực nhận -> 422 | ✅ |  |
| SA-10 | Doanh thu âm -> 422 | ✅ |  |
| SA-11 | Trùng số phiếu thu -> 409 | ✅ |  |
| SA-12 | Doanh thu kỳ đã khóa -> 409 | ✅ |  |
| SA-13 | Content Executive ghi doanh thu -> 422 NOT_SALES_OWNER | ✅ |  |
| SA-14 | Admin xem doanh thu -> 403 | ✅ |  |
| SA-15 | Sales chỉ thấy doanh thu của mình | ✅ |  |
| IN-01 | HR tạo thưởng chưa phân loại thuế (NEEDS_REVIEW) | ✅ |  |
| IN-02 | Trùng sourceRef -> 409 | ✅ |  |
| IN-03 | Employee phân loại thuế -> 403 | ✅ |  |
| IN-04 | Phân loại thuế sai -> 422 | ✅ |  |
| IN-05 | Xác nhận khi chưa phân loại -> 422 TAX_CLASS_REQUIRED | ✅ |  |
| IN-06 | Người hưởng tự xác nhận khoản của mình -> 403 | ✅ |  |
| IN-07 | Giám đốc từ chối khoản thu nhập có lý do | ✅ |  |
| IN-08 | Xác nhận khoản đã từ chối -> 409 | ✅ |  |
| IN-09 | DEDUCTION "Phạt vi phạm nội quy" thiếu căn cứ/bị cấm theo BLLĐ -> 422 | ✅ |  |
| IN-09 | DEDUCTION "Khấu trừ tiền phạt đi muộn" thiếu căn cứ/bị cấm theo BLLĐ -> 422 | ✅ |  |
| IN-09 | COMPENSATION "Bồi thường thiết bị" thiếu căn cứ/bị cấm theo BLLĐ -> 422 | ✅ |  |
| IN-10 | Thu hồi tạm ứng có chứng từ hợp lệ | ✅ |  |
| IN-11 | Hoàn chi (REIMBURSEMENT) tạo được | ✅ |  |
| IN-12 | HR lọc khoản thu nhập theo kỳ | ✅ |  |
| IN-13 | Employee lọc khoản của người khác không thấy dữ liệu người khác | ✅ |  |
| CA-01 | Xem lịch lễ 2026 | ✅ |  |
| CA-02 | Có lịch lễ 2027 | ✅ |  |
| CA-03 | HR thêm ngày lễ | ✅ |  |
| CA-04 | Thêm ngày lễ trùng ngày -> 409 | ✅ |  |
| CA-05 | Thêm ngày lễ vào tháng đã khóa -> 409 PERIOD_FROZEN | ✅ |  |
| CA-06 | Employee thêm ngày lễ -> 403 | ✅ |  |
| CA-07 | HR xóa ngày lễ vừa thêm (204) | ✅ |  |
| CA-08 | Xóa ngày lễ không tồn tại -> 404 | ✅ |  |
| CA-09 | HR đổi phân loại thuế loại phụ cấp | ✅ |  |
| CA-10 | Khôi phục phân loại thuế cũ | ✅ |  |
| CA-11 | Employee đổi phân loại thuế -> 403 | ✅ |  |
| CA-12 | Loại phụ cấp không tồn tại -> 404 | ✅ |  |
| CA-13 | Danh mục /job-titles có dữ liệu (>= 15) | ✅ |  |
| CA-13 | Danh mục /work-schedules có dữ liệu (>= 2) | ✅ |  |
| CA-13 | Danh mục /allowance-types có dữ liệu (>= 6) | ✅ |  |
| CA-13 | Danh mục /tax-brackets có dữ liệu (>= 5) | ✅ |  |
| NT-01 | Đánh dấu một thông báo đã đọc giảm bộ đếm | ✅ |  |
| NT-02 | Đánh dấu thông báo của người khác: không ảnh hưởng (204) | ✅ |  |
| NT-03 | Đánh dấu tất cả đã đọc -> bộ đếm = 0 | ✅ |  |
| NT-04 | Bật/lưu tùy chọn nhận email | ✅ |  |
| NT-05 | Trang thông báo vượt số trang trả rỗng (không lỗi) | ✅ |  |
| NT-06 | page âm / size 0 được chuẩn hóa (không 500) | ✅ |  |
| AU-01 | Lọc nhật ký theo kết quả DENIED | ✅ |  |
| AU-02 | Hành động CREATE_HOLIDAY được ghi lại | ✅ |  |
| AU-03 | Lọc theo ngày tương lai -> rỗng | ✅ |  |
| AU-04 | Ngày lọc sai định dạng -> 422 | ✅ |  |
| AU-05 | Manager xem nhật ký hệ thống -> 403 | ✅ |  |
| AU-06 | Admin xem nhật ký đổi lương: không lộ giá trị trước/sau | ✅ |  |
| AU-07 | Hành vi tự duyệt bị từ chối được ghi nhật ký DENIED | ✅ |  |
| AU-08 | Admin xem nhật ký job nền | ✅ |  |
| AU-09 | Employee xem job nền -> 403 | ✅ |  |
| DA-01 | Dashboard Employee: có chỉ số đúng vai trò, không lộ chỉ số vai trò khác | ✅ |  |
| DA-01 | Dashboard Manager: có chỉ số đúng vai trò, không lộ chỉ số vai trò khác | ✅ |  |
| DA-01 | Dashboard HR: có chỉ số đúng vai trò, không lộ chỉ số vai trò khác | ✅ |  |
| DA-01 | Dashboard Admin: có chỉ số đúng vai trò, không lộ chỉ số vai trò khác | ✅ |  |
| DA-01 | Dashboard Finance: có chỉ số đúng vai trò, không lộ chỉ số vai trò khác | ✅ |  |
| RP-01 | Báo cáo nhân sự lọc trạng thái sai -> 422 | ✅ |  |
| RP-02 | Báo cáo nhân sự lọc ACTIVE: tổng = số nhân viên đang làm việc trên dashboard | ✅ |  |
| RP-03 | Manager chỉ thấy báo cáo nhân sự của team | ✅ |  |
| RP-04 | Năm báo cáo không phải số -> 422 | ✅ |  |
| RP-05 | Báo cáo quỹ lương lọc LOCKED: chỉ gồm kỳ đã khóa (>= 3 kỳ) | ✅ |  |
| RP-06 | Quỹ lương lọc trạng thái sai -> 422 | ✅ |  |
| RP-07 | Quỹ lương kỳ không tồn tại không lỗi 500 | ✅ |  |
| RP-08 | Manager không có grant payroll xem báo cáo quỹ lương -> 403 | ✅ |  |
| PM-01 | Tạo tham số mới hiệu lực tương lai | ✅ |  |
| PM-02 | Tạo phiên bản cùng ngày hiệu lực -> 409 chồng lấn | ✅ |  |
| PM-03 | Phiên bản mới hơn được thêm | ✅ |  |
| PM-04 | Nhóm tham số sai -> 422 | ✅ |  |
| PM-05 | Tham số đã xác nhận thiếu người xác nhận -> 422 | ✅ |  |
| PM-06 | Vùng áp dụng sai -> 422 | ✅ |  |
| PM-07 | Employee tạo tham số -> 403 | ✅ |  |
| PM-08 | Lọc tham số theo nhóm | ✅ |  |
| PM-09 | Admin xem tham số (chỉ đọc, phục vụ cấu hình kỹ thuật) nhưng không tạo được | ✅ |  |
| TX-01 | Tạo biểu thuế mới hợp lệ (3 bậc) | ✅ |  |
| TX-02 | Bậc thuế hở (10.000.000 → 10.000.001) -> 422 | ✅ |  |
| TX-03 | Bậc cuối có giới hạn trên -> 422 | ✅ |  |
| TX-04 | Thuế suất > 100% -> 422 | ✅ |  |
| TX-05 | Thuế suất âm -> 422 | ✅ |  |
| TX-06 | Ngưỡng thu nhập không phải số nguyên VND -> 422 | ✅ |  |
| TX-07 | Biểu thuế rỗng -> 422 | ✅ |  |
| TX-08 | Thiếu căn cứ/nguồn -> 422 | ✅ |  |
| TX-09 | Bộ biểu thuế không hỗ trợ -> 422 | ✅ |  |
| TX-10 | Tạo biểu thuế trùng ngày hiệu lực đã dùng cho kỳ khóa -> 409 | ✅ |  |
| TX-11 | Employee tạo biểu thuế -> 403 | ✅ |  |
| PR-01 | Precheck kỳ 07: 0 lỗi chặn | ✅ |  |
| PR-02 | Employee xem precheck -> 403 | ✅ |  |
| PR-03 | Tính lương kỳ 07 | ✅ |  |
| PR-04 | Mở lại kỳ không nêu lý do -> 422 | ✅ |  |
| PR-05 | Finance (không có PREPARE) mở lại kỳ -> 403 | ✅ |  |
| PR-06 | Mở lại kỳ CALCULATED -> DRAFT, bỏ chốt công | ✅ |  |
| PR-07 | Tính lại: tăng phiên bản tính (calcVersion) | ✅ |  |
| PR-08 | Đối soát kỳ vừa tính lại | ✅ |  |
| PR-09 | Nhật ký kỳ lương ghi đủ các bước (tạo, chốt, tính, mở lại, đối soát) | ✅ |  |
| PR-10 | Employee xem nhật ký kỳ lương -> 403 | ✅ |  |
| PR-11 | HR (PREPARE) xem chi tiết dòng lương | ✅ |  |
| PR-12 | Dòng lương không tồn tại -> 404 | ✅ |  |
| PR-13 | Kỳ lương không tồn tại -> 404 | ✅ |  |
| PR-14 | Finance (VIEW) xem danh sách adjustment | ✅ |  |
| PR-15 | Employee xem adjustment -> 403 | ✅ |  |
| PR-16 | Chi trả kỳ chưa khóa -> 409 | ✅ |  |
| PR-17 | Duyệt adjustment không tồn tại -> 404 | ✅ |  |
| PR-18 | Adjustment cho NV không có dòng lương -> 422 | ✅ |  |
| PR-19 | Loại adjustment sai -> 422 | ✅ |  |
| PR-20 | Adjustment thiếu lý do/minh chứng -> 422 | ✅ |  |
| PR-21 | NV xem phiếu lương 3 kỳ đã khóa, mới nhất trước | ✅ |  |
| PR-22 | Chi tiết phiếu lương có thu nhập, khấu trừ, thực nhận | ✅ |  |
| PR-23 | PDF phiếu lương hợp lệ, có dấu hiệu nội dung (> 1KB) | ✅ |  |
| PR-24 | Phiếu lương không tồn tại -> 404 | ✅ |  |
| PR-25 | Admin xem phiếu lương của mình -> 403 | ✅ |  |
| PR-26 | Finance (VIEW) không đọc phiếu cá nhân của NV khác qua /payslips/{id} (404) hoặc được phép theo phân quyền | ✅ |  |

### Bộ KIOSK sẵn có của nhóm (35 ca)

| STT | Nội dung | KQ |
|---|---|---|
| 1 | KIOSK login: role KIOSK, gắn điểm quầy | ✅ |
| 2 | KIOSK token ~12 giờ | ✅ |
| 3 | GET /kiosk/me | ✅ |
| 4 | PM-21 KIOSK gọi /attendance/today -> 403 | ✅ |
| 5 | PM-21 KIOSK gọi /employees -> 403 | ✅ |
| 6 | PM-21 KIOSK gọi /attendance/my-qr -> 403 | ✅ |
| 7 | PM-22 Employee gọi /kiosk/scan -> 403 | ✅ |
| 8 | PM-22 Admin gọi /kiosk/scan -> 403 | ✅ |
| 9 | Admin gọi /attendance/my-qr -> 403 | ✅ |
| 10 | Không token gọi /kiosk/scan -> 401 | ✅ |
| 11 | API cũ /attendance/check-in không còn | ✅ |
| 12 | API cũ /attendance/qr không còn | ✅ |
| 13 | PM-23 QR sai định dạng -> 422 QR_INVALID | ✅ |
| 14 | PM-23 QR không do server cấp -> 422 QR_INVALID | ✅ |
| 15 | Employee lấy QR cá nhân, hạn 15 giây | ✅ |
| 16 | Quét QR -> 200 CHECK_IN, chưa ghi công | ✅ |
| 17 | Sau quét chưa có bản ghi công | ✅ |
| 18 | Quét lại cùng mã -> 422 QR_USED | ✅ |
| 19 | Gửi thiếu ảnh -> 422 PHOTO_REQUIRED | ✅ |
| 20 | Ảnh quá 200 KB -> 422 PHOTO_TOO_LARGE | ✅ |
| 21 | Gửi ảnh -> 200 ghi check-in | ✅ |
| 22 | Gửi lại phiên đã dùng -> 422 QR_USED | ✅ |
| 23 | Bản ghi hôm nay có giờ vào, điểm, máy quầy, ảnh | ✅ |
| 24 | Nhân viên xem ảnh của mình | ✅ |
| 25 | Nhân viên khác không xem được ảnh | ✅ |
| 26 | Admin không xem được ảnh | ✅ |
| 27 | Quét lại ngay sau check-in -> 409 TOO_SOON_TO_CHECK_OUT | ✅ |
| 28 | Mã cũ bị thay bằng mã mới -> 422 QR_EXPIRED | ✅ |
| 29 | PM-23 QR quá 15 giây -> 422 QR_EXPIRED | ✅ |
| 30 | HR xem điểm chấm công có kioskCount, không còn photoRequired | ✅ |
| 31 | Tạo KIOSK thiếu điểm -> 422 | ✅ |
| 32 | Tạo KIOSK gắn nhân viên -> 422 | ✅ |
| 33 | Admin tạo tài khoản KIOSK gắn điểm | ✅ |
| 34 | Không đổi KIOSK thành role khác -> 422 | ✅ |
| 35 | HR không tự tạo được tài khoản KIOSK -> 403 | ✅ |

### Unit test backend (44 ca)

| Lớp kiểm thử | Số ca | KQ |
|---|---:|---|
| `com.hrflow.attendance.AttendanceCalcTest` | 9 | ✅ |
| `com.hrflow.common.MiscControllerReportTest` | 3 | ✅ |
| `com.hrflow.common.util.ValidateTest` | 4 | ✅ |
| `com.hrflow.common.util.XlsxWriterTest` | 2 | ✅ |
| `com.hrflow.income.DeductionPolicyTest` | 4 | ✅ |
| `com.hrflow.leave.AnnualEntitlementTest` | 4 | ✅ |
| `com.hrflow.overtime.OvertimeServiceTest` | 4 | ✅ |
| `com.hrflow.payroll.PayrollEngineTest` | 14 | ✅ |

---

## Bổ sung: kết quả sau khi hoàn thiện (29/11/2026)

| Hạng mục | Kết quả |
|---|---|
| Unit test (JUnit) | 52/52 đạt |
| Playwright API | 313/313 đạt |
| Playwright giao diện (Chromium) | 44/44 đạt |
| Bộ Python mở rộng t1–t8 | 51 + 125 + 89 + 72 + 16 + 143 + 338 + 43 = **877/877 đạt** |
| Độ phủ code (tích hợp, JaCoCo gộp) | **90,3%** dòng code (ngưỡng yêu cầu ≥ 60%) |
| OpenAPI | 3.1.0, hợp lệ (openapi-spec-validator) |
| Email service | Hàng đợi `email_log` + Mailpit, đã kiểm thử (t8, Playwright) |
| Mã hóa CCCD/STK | AES-256-GCM, CSDL không còn bản rõ (ENC-16/17) |

Ghi chú: độ phủ được đo bằng cách chạy toàn bộ Playwright và Python trên backend có JaCoCo agent, đối chiếu với đúng class trong container (khác bản build cục bộ sẽ không khớp mã băm).
