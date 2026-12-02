# Hiểu phần Hiếu phụ trách trong HRFlow

Tài liệu này giúp Hiếu nắm luồng chấm công, nghỉ phép, OT và lương để trao đổi với nhóm và tự giải thích khi demo. Theo [phân công trong README](../README.md#nhóm-thực-hiện), phần code chính của Hiếu là engine lương, khóa kỳ và OT; chấm công, nghỉ phép, OT cũng thuộc phạm vi tái kiểm thử. Các màn hình và dữ liệu này liên kết với nhau, nên cần hiểu cả chuỗi.

## 1. Nhìn toàn bộ hệ thống trong một phút

HNQ Media bán dịch vụ truyền thông: Sales tìm khách → Account cùng bộ phận chuyên môn chốt phạm vi và hợp đồng → Content, Design, Digital Marketing thực hiện → khách nghiệm thu → Finance xác nhận tiền đã thu. HRFlow tập trung vào **nhân sự và tiền lương**: nhân viên điểm danh, xin nghỉ, đăng ký OT; người có trách nhiệm xác nhận; HR tổng hợp công và tính lương; Finance đối soát, Giám đốc duyệt, Finance khóa kỳ và chi trả. HRFlow không thay thế phần mềm bán hàng hay quản lý dự án. Xem [hồ sơ công ty](company_profile.md#12-quy-trình-kinh-doanh-tổng-quát).

Hãy nhớ hai đường dữ liệu:

```text
QR điểm danh + lịch làm việc + nghỉ phép đã duyệt → bảng công → chốt công
Giờ công đã chốt + OT thực tế đủ điều kiện + phụ cấp/thưởng → tính lương → duyệt → khóa → phiếu lương
```

**Chốt công** là cố định dữ liệu đầu vào của tháng. **Khóa kỳ lương** là cố định kết quả sau khi tính, đối soát và duyệt. Đây là hai bước khác nhau.

## 2. Công ty làm việc và tính công ra sao?

Full-time làm thứ Hai đến thứ Sáu, **08:30–12:00 và 13:00–17:30**; nghỉ trưa không tính công. Tổng cộng 8 giờ/ngày, 40 giờ/tuần. Part-time trong dữ liệu mẫu làm **08:30–12:30**, 4 giờ/ngày, 20 giờ/tuần. Mỗi người được tính theo lịch cá nhân có hiệu lực, không mặc định tháng nào cũng 22 hoặc 26 công. Xem [lịch làm việc](company_profile.md#5-lịch-làm-việc-và-chấm-công).

Ví dụ: nhân viên full-time vào lúc 08:40 và về 17:30 được ghi **trễ 10 phút**, thời gian làm thường là 7 giờ 50 phút. Không có dung sai tự động 15 phút và không có khoản **phạt tiền đi trễ**. Nếu chưa có giờ bù hợp lệ, lương theo công phản ánh 10 phút thiếu; nếu có giải trình/giờ bù được xác nhận, HR đối soát lại. Thiếu check-in hoặc check-out của ngày đã qua thì đánh dấu `NEEDS_REVIEW`, không tự xem là đủ công hay 0 công. Xem [quy tắc lương](payroll_rules.md#3-ngày-công-và-lương-theo-công).

### Điểm danh bằng QR đi qua code thế nào?

1. Nhân viên bấm **Chấm công**. Giao diện gọi `GET /api/v1/attendance/my-qr`. Backend lấy nhân viên từ phiên đăng nhập, tạo mã ngẫu nhiên dùng một lần, mặc định hết hạn sau **15 giây**, lưu ở `employee_qr_token`, rồi trả mã về màn hình.
2. Máy quầy đăng nhập bằng tài khoản `KIOSK`, dùng camera đọc QR và gọi `POST /api/v1/kiosk/scan`. Backend kiểm tra máy quầy, mã, nhân viên và kỳ công; từ bản ghi hôm nay, nó quyết định lượt này là `CHECK_IN` hay `CHECK_OUT`.
3. Máy quầy chụp ảnh và gọi `POST /api/v1/kiosk/punch`. Backend kiểm tra phiên quét còn hạn, ảnh hợp lệ, rồi lưu ảnh vào `attendance_photo` và giờ vào/ra vào `attendance_record`. **Quét QR mà chưa gửi ảnh thì chưa ghi công.**
4. Hệ thống so giờ thực tế với lịch làm việc để ghi giờ làm, phút trễ/sớm. Bảng công dùng kết quả này cùng nghỉ phép hợp lệ. Khi HR chốt công, dữ liệu của kỳ được lưu vào `timesheet_snapshot` cho bước tính lương.

Mã QR hết hạn/đã dùng, thiếu ảnh, check-out quá sớm (mặc định dưới 30 phút sau check-in), hoặc ngày công đã khóa đều bị chặn. Đọc [EmployeeQrService](../backend/src/main/java/com/hrflow/attendance/EmployeeQrService.java), [KioskService](../backend/src/main/java/com/hrflow/attendance/KioskService.java) và [TimesheetService](../backend/src/main/java/com/hrflow/attendance/TimesheetService.java).

## 3. Nghỉ phép ảnh hưởng bảng công thế nào?

Nhân viên lập đơn → gửi duyệt → người duyệt đúng tuyến chấp nhận hoặc từ chối. Hệ thống lưu đơn ở `leave_request` và từng ngày nghỉ ở `leave_request_day`. Lead chỉ duyệt đơn đúng tuyến được cấu hình; người tạo không tự duyệt đơn mình. Đơn còn chờ duyệt phải được xử lý trước khi chốt công, không tự coi là nghỉ không lương.

- **Nghỉ có lương đã duyệt:** thời gian nghỉ hợp lệ được cộng vào giờ được trả lương, tối đa bằng giờ chuẩn của ca; không trả trùng một phút vừa làm vừa nghỉ.
- **Nghỉ không lương đã duyệt:** không cộng giờ nghỉ đó vào giờ được trả lương, nên lương theo công có thể thấp hơn.
- **Nghỉ vào ngày vốn không phải đi làm:** không tự trừ phép năm.

Đường code chính: [LeaveController](../backend/src/main/java/com/hrflow/leave/LeaveController.java) → [LeaveService](../backend/src/main/java/com/hrflow/leave/LeaveService.java) → [TimesheetService](../backend/src/main/java/com/hrflow/attendance/TimesheetService.java).

## 4. OT chạy theo thứ tự nào?

```text
Manager/HR tạo và công bố lịch OT
→ nhân viên thuộc lịch đồng ý và đăng ký giờ
→ người duyệt đúng tuyến duyệt hoặc từ chối
→ sau ngày làm, Manager/HR xác nhận giờ thực tế
→ HR đối chiếu
→ kỳ lương lấy giờ đủ điều kiện để trả OT
```

Lịch nằm ở `ot_schedule`, nhân viên được mời nằm ở `ot_schedule_target`, đơn đăng ký và giờ duyệt/thực tế nằm ở `ot_registration`. Khi đăng ký, backend kiểm tra lịch đã công bố, đúng người được mời, không đăng ký trùng/chồng giờ và không vượt giới hạn OT. Người làm OT không được tự xác nhận giờ thực tế của mình. Xem [OvertimeController](../backend/src/main/java/com/hrflow/overtime/OvertimeController.java) và [OvertimeService](../backend/src/main/java/com/hrflow/overtime/OvertimeService.java).

**Ba con số cần phân biệt:** giờ *đăng ký*, giờ *được duyệt*, giờ *thực tế đã xác nhận*. Ví dụ đăng ký 3 giờ, duyệt 3 giờ nhưng chỉ làm 2 giờ thì trả theo **2 giờ**. Nếu thực tế vượt giờ duyệt, phần vượt cần xác nhận và minh chứng riêng; không mặc nhiên cộng toàn bộ. Chỉ đăng ký hoặc chỉ được duyệt mà không làm thật thì không tự sinh tiền OT.

Khi tính lương, [SnapshotBuilder](../backend/src/main/java/com/hrflow/payroll/SnapshotBuilder.java) lấy OT đủ điều kiện, loại phút trùng giờ làm thường, rồi tách đoạn tại **00:00, 06:00, 22:00** và theo loại ngày. Vì vậy một lượt OT thực tế kéo qua nửa đêm có thể mang hai cách tính. Hệ số OT ban ngày trong quy tắc công ty là **1,5** ngày thường, **2** ngày nghỉ tuần, **3** ngày lễ; giờ đêm có phần cộng thêm theo [quy tắc OT](payroll_rules.md#4-ot-và-làm-đêm). Không lấy nguyên lịch OT để trả lương.

## 5. Engine lương tính gì?

Đầu vào của một nhân viên gồm giờ công đã chốt, mức lương và lịch có hiệu lực, phụ cấp đủ điều kiện, OT thực tế, hoa hồng/thưởng, hồ sơ bảo hiểm, phương pháp tính thuế và các khoản khấu trừ/điều chỉnh.

### Tính tay theo thứ tự

1. **Lương theo công** = `lương tháng × giờ được trả / giờ chuẩn` (nếu đổi mức lương giữa tháng thì tách từng giai đoạn). Ví dụ lương 8 triệu, chuẩn 160 giờ, được trả 144 giờ → **7,2 triệu**.
2. **Gross** = lương theo công + OT + phụ cấp + hoa hồng + thưởng + khoản bổ sung/điều chỉnh thuộc Gross. Mỗi khoản chỉ cộng một lần.
3. Bảo hiểm được tính theo **mức đóng bảo hiểm đã xác nhận**, đối tượng từng quỹ và mức trần có hiệu lực; không mặc định lấy toàn bộ Gross.
4. Thuế TNCN dùng phương pháp và tham số có hiệu lực tại thời điểm chi trả; khoản được miễn/không chịu thuế được phân loại riêng. Thiếu hồ sơ thuế hoặc bảo hiểm thì đánh dấu cần xem lại, không đoán ra số 0.
5. **Net entitlement** = Gross − bảo hiểm người lao động − thuế − khấu trừ hợp lệ + điều chỉnh Net. **Thực chi** = Net entitlement − thu hồi tạm ứng + hoàn chi. Hoàn chi không phải Gross.

Các phép tính tiền dùng `BigDecimal`; kết quả từng dòng tiền cuối làm tròn đến **1 đồng theo HALF_UP**, không dùng số thực `float`/`double`. Đọc [PayrollEngine](../backend/src/main/java/com/hrflow/payroll/PayrollEngine.java) và [payroll_rules](payroll_rules.md).

### Sales đạt KPI khác gì?

Chỉ **Sales Executive được giao sở hữu doanh thu** hưởng chính sách này. Doanh thu phải thuộc dịch vụ đã nghiệm thu, tiền đã thực nhận, loại VAT/chi hộ/quản lý trùng và được Sales Manager, Finance xác nhận. Chỉ ký hợp đồng chưa đủ. Xem [quy định Sales](company_profile.md#9-kpi-và-hoa-hồng-sales).

- Hoa hồng = **2% × doanh thu đủ điều kiện**, kể cả chưa đạt KPI.
- Chỉ tiêu đủ tháng = **100 triệu**. Đạt từ 100% trở lên thì thêm **1,5 triệu thưởng KPI**; dưới 100% thì không có khoản thưởng này. Vượt 100% không tự tăng mức thưởng 1,5 triệu.
- Ví dụ doanh thu 80/100/150 triệu → hoa hồng 1,6/2/3 triệu; thưởng KPI 0/1,5/1,5 triệu. Lương theo công và phụ cấp vẫn tính riêng.
- Nếu Sales chỉ đảm nhiệm vị trí một phần tháng, chỉ tiêu được chia theo ngày làm việc theo lịch của giai đoạn đảm nhiệm; hoa hồng vẫn theo doanh thu hợp lệ thực tế.

## 6. Một kỳ lương đi từ đầu đến cuối thế nào?

```text
DRAFT → chốt công → CALCULATED → Finance đối soát → Giám đốc APPROVED
→ Finance LOCKED → ghi nhận chi trả và phát hành phiếu lương
```

HR có quyền `PREPARE` tạo kỳ, kiểm tra dữ liệu và tính lương. `PayrollService` chặn tính nếu chưa chốt công. Bước chốt công tạo `timesheet_snapshot`; tính lương ghi `payroll_line` và `payroll_line_item`. Người khác có `VIEW` đối soát. Giám đốc có grant `APPROVE` duyệt, Finance Manager có grant `LOCK` khóa. Sau khóa, hệ thống xếp việc tạo `payslip` PDF; trạng thái chi trả được ghi riêng. Không có đường mở lại kỳ `APPROVED`/`LOCKED`; sai sót được ghi bằng `payroll_adjustment` ở kỳ mở sau. Xem [PayrollService](../backend/src/main/java/com/hrflow/payroll/PayrollService.java).

Theo lịch nghiệp vụ của HNQ: **ngày 01–02 tháng sau** xử lý công/phép/OT và doanh thu; **ngày 03** HR tính; **ngày 04** Finance đối soát, Giám đốc duyệt, Finance khóa; **ngày 05** chi trả/phát hành phiếu. Ngày 04 là mốc con người thực hiện, **không phải hệ thống tự khóa đúng 00:00**. Nếu ngày 05 là ngày nghỉ, công ty trả vào ngày làm việc liền trước. Xem [lịch xử lý](company_profile.md#111-lịch-xử-lý-hằng-tháng).

**Ai chặn sửa/xóa?** Web chỉ ẩn các nút không phù hợp. Backend kiểm tra grant và trạng thái dù người dùng tự gọi API. PostgreSQL có **trigger** chặn sửa/xóa kết quả lương của kỳ đã duyệt/khóa; kỳ lương chỉ được xóa ở trạng thái `DRAFT`. Kỳ `LOCKED` chỉ còn cập nhật thông tin chi trả/phát hành, không sửa tiền. Xem [trigger database](../backend/src/main/resources/db/migration/V18__guards_and_triggers.sql).

## 7. Ai được làm gì?

| Người dùng | Được làm trong phần này | Không được mặc nhiên làm |
|---|---|---|
| Nhân viên | QR, xem công/phiếu lương của mình, gửi đơn nghỉ/OT | Duyệt đơn mình, xem bảng lương toàn công ty |
| Lead/Manager | Xem công nhóm; duyệt PTO/OT đúng tuyến | Xem lương cấp dưới nếu chưa được cấp quyền |
| HR | Kiểm tra công/phép/OT; chuẩn bị và tính lương nếu có `PREPARE` | Tự duyệt bảng lương mình lập |
| Giám đốc | Duyệt kỳ sau đối soát nếu có `APPROVE` | Tự có mọi quyền chỉ vì chức danh Giám đốc |
| Finance Manager | Đối soát nếu có `VIEW`, khóa nếu có `LOCK`, ghi nhận chi trả | Tự có quyền duyệt `APPROVE` |
| Admin | Quản lý tài khoản/cấu hình kỹ thuật | Xem, duyệt, khóa lương |
| Tài khoản máy quầy `KIOSK` | Quét QR và gửi ảnh điểm danh tại điểm gắn với máy | Xem hồ sơ, bảng công hoặc lương |

Các quyền payroll `VIEW`, `PREPARE`, `APPROVE`, `LOCK` được **cấp riêng theo tài khoản**; chức danh và role nền tảng không tự cấp quyền. Xem [ma trận quyền](permission_matrix.md).

## 8. Công nghệ trong phần này làm nhiệm vụ gì?

| Công nghệ | Vai trò dễ hiểu |
|---|---|
| React, Tailwind | Màn hình nhân viên, máy quầy, đơn nghỉ, OT, kỳ lương; bố cục giao diện |
| `qrcode.react`, `jsQR`, camera | Hiển thị QR cá nhân và đọc QR trên máy quầy |
| Java, Spring Boot | API, kiểm tra quyền/quy tắc, tổng hợp công và tính lương |
| JWT/Spring Security | Biết ai đang đăng nhập, chặn người gọi sai quyền |
| PostgreSQL | Lưu hồ sơ, công, phép, OT, lương; trigger bảo vệ kỳ đã chốt |
| Flyway | Áp dụng các thay đổi database theo thứ tự phiên bản cho mọi máy |
| JUnit | Kiểm thử công thức lương và các ca OT đặc biệt |
| Docker Compose | Chạy frontend, backend, database và hộp thư demo cùng môi trường |

## 9. Demo ngắn và cách tự kiểm tra mình đã hiểu

Web chạy tại `http://localhost:3000` sau `docker compose up -d --build`. Tài khoản demo và mật khẩu có trong [README](../README.md#chạy-trên-máy); email mẫu hiện dùng tên miền **`@hnqmedia.com`**.

**Demo nhẹ, không sửa dữ liệu:** đăng nhập HR `nv004@hnqmedia.com`, mở **Kỳ lương** và một kỳ mẫu để chỉ các dòng lương, OT, bảo hiểm, thuế, thực chi. Đăng xuất, đăng nhập nhân viên `nv009@hnqmedia.com`, thử vào `/payroll`: web báo không có quyền; backend cũng trả `403` nếu gọi API trực tiếp. Sau đó ở tài khoản nhân viên mở **Chấm công**, bấm **Chấm công vào** để thấy QR đếm ngược và tự đổi. Chỉ hiện mã chưa ghi giờ công; máy quầy còn phải quét và chụp ảnh.

Trước khi giải thích với nhóm, hãy tự trả lời được bốn câu này:

1. **Đi trễ 10 phút bị gì?** Ghi trễ 10 phút và đối soát công; không phạt tiền riêng. Chưa có giờ bù được xác nhận thì thiếu 10 phút công.
2. **Đăng ký OT 3 giờ, làm thật 2 giờ?** Chỉ tính 2 giờ đã xác nhận, không trả theo số đăng ký.
3. **Sales đạt 100 triệu khác Sales đạt 80 triệu?** Cả hai có hoa hồng 2% doanh thu hợp lệ; người đạt 100 triệu được thêm 1,5 triệu thưởng KPI.
4. **Vì sao không sửa kỳ đã khóa?** Để số tiền đã duyệt/chi trả không thay đổi âm thầm. Backend kiểm tra trạng thái, trigger trong PostgreSQL chặn ghi sai, và sai sót đi vào điều chỉnh kỳ sau.
