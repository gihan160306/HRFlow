# PCL – NHẬT KÝ ĐÓNG GÓP CÁ NHÂN – HRFlow

> **Mục đích:** ghi rõ mỗi thành viên đã làm gì, khi nào, kèm bằng chứng kiểm chứng được (commit, file, báo cáo).
> **Nguồn bằng chứng:** lịch sử Git của repo (98 commit, 07/09 – 30/11/2026), kế hoạch phân công ban đầu `Task.md` và bản phân công 17/11 `docs/phan_cong_hoan_thien.md` (hai file đã xóa khỏi repo ngày 30/11/2026; xem lại bằng `git show 14a0079:Task.md` và `git show fbc0a62:docs/phan_cong_hoan_thien.md`), các báo cáo kiểm thử trong `docs/`.
> **Cập nhật:** 30/11/2026.
> **Việc từng thành viên cần làm trước khi nộp:** đọc phần của mình, bổ sung việc đã làm nhưng không thể hiện qua commit (họp, khảo sát, kiểm thử tay, viết báo cáo, làm slide…), điền mục "Tự đánh giá" và ký xác nhận ở mục 7.

## 1. Bảng tổng hợp

| Thành viên | Vai trò | Thời gian tham gia | Số commit (không tính merge) | Mảng đóng góp chính |
|---|---|---|---:|---|
| Hồ Thị Gia Hân | Trưởng nhóm, PO/Scrum Master, backend, tích hợp | 07/09 – 02/12 | 48 | Kiến trúc, CSDL, backend, chấm công tại quầy, kiểm thử tự động, CI, tài liệu SRS/OpenAPI/UML |
| Trần Thị Lệ Hoa | Nghiệp vụ công ty, CSDL, báo cáo | 07/09 – 02/12 | 29 | Repo đầu tiên, sơ đồ luồng, ERD, hồ sơ công ty, dữ liệu 100 nhân viên, sửa lỗi tham số lương, thuế, báo cáo |
| Đặng Minh Hiếu | Tính lương, chấm công/OT, tái kiểm thử | 07/09 – 02/12 | 5 | Use Case và sơ đồ lớp module 2, engine lương đầu tiên, sửa OT qua nửa đêm, tái kiểm thử "Người 2" |
| Nguyễn Hoàng Phương Ngân | Giao diện, phân quyền | 07/09 – 02/12 | 12 | Ma trận phân quyền, sửa 6 lỗi giao diện và validate (7 commit) |
| Hồ Vinh Quan | Kiểm thử (tester) | 07/09 – khoảng giữa 11/2026 | 0 | Không có commit trong repo; nhóm bổ sung đóng góp (mục 6) |

**Lưu ý khi đọc số liệu:** số commit chỉ là một chỉ số tham khảo. Một commit có thể rất nhỏ (sửa một sơ đồ) hoặc rất lớn (dựng lại cả CSDL). Số dòng code cũng không công bằng vì có file sinh tự động. Việc không ra code như phân tích nghiệp vụ, kiểm thử tay, họp, viết báo cáo cần được ghi bổ sung.

## 2. Hồ Thị Gia Hân – Trưởng nhóm

**Nhiệm vụ được giao** (`Task.md` Thành viên 1): quản lý dự án, thống nhất nghiệp vụ, backend nền tảng, tích hợp, kiểm soát chất lượng, chuẩn bị demo. Từ khoảng giữa tháng 11 nhận thêm phần kiểm thử tự động và CI của Hồ Vinh Quan.

| Sprint | Ngày | Công việc | Bằng chứng |
|---|---|---|---|
| S1 | 18/09 | Khởi tạo cấu trúc thư mục theo Git flow, merge PR #2 | `a186be0`, `bdbbcdf` |
| S1 | 18/09 | README, `.gitignore`, `.env.example`, sắp xếp file drawio | `1b903d3`, `3d4b988`, `6944a4a`, `ccf8cfa`, `c9eb3da` |
| S1 | 21–22/09 | Cấu hình backend, Docker, khung frontend; sửa tương thích Java | `8b1b246`, `f8f5721`, `84f6ef2`, `5239d53` |
| S1 | 22/09 | OpenAPI, database outline, ma trận RBAC bản nháp | `334962c` |
| S1 | 25/09 | Use Case và sơ đồ lớp module 1, 4 | `3625b2c`, `c3d067b` |
| S1 | 03/10 | Sơ đồ trạng thái | `31c91e7` |
| S2 | 07/10 | SRS bản đầu, `payroll_rules.md`, cập nhật OpenAPI | `c125cc6`, `d949830` |
| S2 | 22/10 | Khung backend và frontend các module; sửa health check; file phân công và hướng dẫn cài đặt | `f54a198`, `d1b5687`, `df2c4ca` |
| S3 | 05–13/11 | SRS 3.2–3.3, `database_design.md`, đồng bộ OpenAPI với baseline | `5f53f52`, `33ef1d0`, `34cb8ec` |
| S3 | 13/11 | Dựng lại CSDL 52 bảng (V16–V20), trigger append-only, dữ liệu tham chiếu | `703cdbc` |
| S3 | 14–17/11 | Chỉnh backend, frontend theo schema mới; làm lại giao diện | `55c493c`, `ac03909`, `2d9bf91` |
| S3 | 17/11 | Soạn file phân công kiểm tra cho 4 thành viên | `29e4018` (`docs/phan_cong_hoan_thien.md`) |
| S3 | 21/11 | Change request DEC-10: chấm công tại quầy bằng QR cá nhân và máy KIOSK; SRS 3.4 | `14a0079`, `b955c3c` |
| S3 | 22/11 | PDF hợp đồng, phiếu lương; form xung đột lợi ích; grant VIEW cho Finance | `22b8464`, `1274e49`, `f76ba9a` |
| S3 | 29/11 | Kiểm thử toàn hệ thống, sửa lỗi OT trùng giờ, quỹ phép, nghỉ việc tương lai, job nền | `93f382f` |
| S3 | 29/11 | Xuất Excel; validate form, trang quỹ phép, trang 403, bảo mật nginx | `fb76e54`, `8617ec9` |
| S3 | 29/11 | Bộ kiểm thử hồi quy API (t1–t8), CI GitHub Actions, báo cáo kiểm thử | `ae2fb69`, `076ed91` |
| S3 | 29/11 | Email service, mã hóa CCCD/STK, OpenAPI 3.1, Playwright, JaCoCo; sửa race condition đơn nghỉ | `98784fb`, `cd29949` |
| S3 | 29–30/11 | Sửa 5 lỗi cuối; đồng bộ SRS, README, hướng dẫn cài đặt, OpenAPI 175 thao tác; vẽ lại UML | `df51d5f`, `fbc0a62`, `9bc7894`, `6f810cc` |
| S3 | 21/11 – 30/11 | Báo cáo cuối kỳ Word, tài liệu quản lý dự án | `docs/BaoCao_CuoiKi_CNPM_HRFlow_v2.docx`, `docs/quan_ly_du_an/` |

**Unit test do Gia Hân viết:** `AttendanceCalcTest`, `PayrollEngineTest`, `AnnualEntitlementTest`, `LoginRateLimiterTest`, `EmailServiceTest`, `ValidateTest`, `XlsxWriterTest`, `FieldCryptoTest`.
**Có dùng AI:** có, xem `ai_audit_log.md` mục 3.1.

**Tự đánh giá (Gia Hân điền):** …

## 3. Trần Thị Lệ Hoa

**Nhiệm vụ được giao:** nghiệp vụ công ty Marketing giả lập, dữ liệu nhân sự, CSDL (`Task.md` Thành viên 2); kiểm tra CSDL, migration, dữ liệu mẫu (`phan_cong_hoan_thien.md` mục 3).

| Sprint | Ngày | Công việc | Bằng chứng |
|---|---|---|---|
| S1 | 07/09 | Tạo repo, commit đầu tiên | `e986d51` |
| S1 | 17–18/09 | Vẽ luồng chấm công và luồng nghỉ phép (drawio) | 16 commit từ `d2aa78d` đến `aff26da`; `docs/architecture/` |
| S1 | 27/09 | Sơ đồ lớp miền tổng quan | `2dbfd0d` |
| S1 | 03/10 | ERD | `bf799d1` |
| S2 | 23/10 | Hồ sơ công ty HNQ Media, ánh xạ RBAC | `df7ac33`, `e06ac93` |
| S2 | 29/10 | Gộp nhánh, cập nhật tài liệu nghiệp vụ | `5185b8b` |
| S3 | 14/11 | Tăng quy mô công ty lên 100 nhân viên | `3fca897` |
| S3 | 28/11 | BUG-02 chặn chồng hiệu lực tham số lương | `257dce7` |
| S3 | 28/11 | BUG-03 quản lý phiên bản và hiệu lực biểu thuế | `3bc153c` |
| S3 | 28/11 | BUG-04 điều chỉnh chỉ áp vào kỳ sau kỳ gốc | `5c7ce30` |
| S3 | 28/11 | BUG-05 chặn khoản khấu trừ bị cấm; unit test `DeductionPolicyTest` | `5c22895` |
| S3 | 28/11 | BUG-06 bộ lọc năm và trạng thái kỳ lương | `7b36aa1` |
| S3 | 28/11 | BUG-08, BUG-09 hoàn thiện báo cáo, xuất CSV; unit test `MiscControllerReportTest` | `496824b` |
| S3 | 28/11 | Cải tiến giao diện, nhóm menu sidebar | `5762ee0` |

**Bổ sung (Lệ Hoa điền):** việc không thể hiện trong commit, ví dụ khảo sát nghiệp vụ, kiểm tra dữ liệu mẫu, phần viết báo cáo, slide… 
**Có dùng AI:** … (điền vào `ai_audit_log.md` mục 3.2)
**Tự đánh giá:** …

## 4. Đặng Minh Hiếu

**Nhiệm vụ được giao:** chấm công, nghỉ phép, OT (`Task.md` Thành viên 3); phần lương (`phan_cong_hoan_thien.md` mục 2, từ 17/11).

| Sprint | Ngày | Công việc | Bằng chứng |
|---|---|---|---|
| S1 | 25/09 | Use Case module 2 (chấm công, nghỉ phép) | `3a6ed42` |
| S1 | 26/09 | Sơ đồ lớp module 2 | `3ec9db0`, `e60f93d` |
| S2 | 28/10 | Engine tính lương đã kiểm chứng, khóa kỳ lương, unit test `PayrollCalculatorTest`, cập nhật `payroll_rules.md`, `payroll_implementation.md`, giao diện lương và phiếu lương (22 file, +1.317 dòng) | `dc4f795` |
| S3 | 26/11 | Tái kiểm thử "Người 2": 38 mã ca chấm công tại quầy, điều chỉnh công, nghỉ phép, OT | `docs/test_report_person2_2026-11-26.md` |
| S3 | 28/11 | Sửa ATT-03, KIO-02 (đồng bộ điều chỉnh công và QR); tái kiểm thử lần 2 | `ce74290`; `docs/test_report_person2_2026-11-28.md` |
| S3 | 28/11 | BUG-14 ghi nhận OT qua nửa đêm theo từng ngày; unit test `OvertimeServiceTest` | `239f417` |

**Bổ sung (Minh Hiếu điền):** đối chiếu công thức lương với `payroll_rules.md`, tính tay các trường hợp lương, kiểm thử thủ công khác…
**Có dùng AI:** … (điền vào `ai_audit_log.md` mục 3.3)
**Tự đánh giá:** …

## 5. Nguyễn Hoàng Phương Ngân

**Nhiệm vụ được giao:** giao diện HR/Admin, phiếu lương, kiểm thử giao diện (`Task.md` Thành viên 5); toàn bộ frontend (`phan_cong_hoan_thien.md` mục 4).

| Sprint | Ngày | Công việc | Bằng chứng |
|---|---|---|---|
| S1 | 22/09 | Tải lên tài liệu giai đoạn 1–6 (file zip, sau đó xóa) | `9dca1ae`, `ffd55a7`, `41d30e9` |
| S2 | 28/10 | Chốt ma trận phân quyền `permission_matrix.md`, đối chiếu migration | `32fa7e0` |
| S3 | 28/11 | BUG-01 tìm kiếm, lọc, phân trang tài khoản | `c765b1a` |
| S3 | 28/11 | BUG-10 thông báo lỗi ngày hiệu lực lương dễ hiểu | `5191c25` |
| S3 | 28/11 | BUG-11 thông báo và duyệt thay người duyệt chính | `8f38563` |
| S3 | 28/11 | BUG-12 validate ngày sinh | `558dbcb` |
| S3 | 28/11 | BUG-13 đồng bộ ngày nghỉ việc với xác thực JWT | `c2c22a1` |
| S3 | 28/11 | BUG-15 hiển thị thời gian khóa tài khoản | `690c903` |
| S3 | 28/11 | Sửa cảnh báo cấu hình TypeScript | `dd0d392` |
| S3 | 29/11 | BUG-12 validate CCCD, mã số thuế, số điện thoại | `5a487ce` |

**Bổ sung (Phương Ngân điền):** kiểm thử giao diện theo vai trò, chụp màn hình demo, phần viết báo cáo…
**Có dùng AI:** … (điền vào `ai_audit_log.md` mục 3.4)
**Tự đánh giá:** …

## 6. Hồ Vinh Quan – đã rời nhóm

**Nhiệm vụ được giao:** ban đầu là Payroll Engineer (`Task.md` Thành viên 4); theo kế hoạch 17/11 là kiểm thử (`phan_cong_hoan_thien.md` mục 5): test plan, unit test, test phân quyền, test tích hợp, CI, test giao diện.

**Bằng chứng trong repo:** không có commit nào dưới tên Quan. Không có file test, tài liệu kiểm thử nào ghi tên Quan.

**Thời điểm rời nhóm:** khoảng giữa tháng 11/2026. Kế hoạch ngày 17/11 vẫn giao việc cho Quan. **Nhóm xác nhận ngày chính xác.**

**Đóng góp trước khi rời nhóm (nhóm điền nếu có, kèm bằng chứng như tin nhắn, file gửi qua nhóm chat, biên bản họp):**

| Ngày | Công việc | Bằng chứng |
|---|---|---|
| … | … | … |

**Phần việc đã được chia lại:** xem `sprint_plan.md` mục 5.4.

## 7. Thống nhất tỷ lệ đóng góp và xác nhận

Nhóm họp, thống nhất tỷ lệ đóng góp (tổng 100%) dựa trên bảng ở các mục 2–6 và phần bổ sung của từng người.

| Thành viên | Tỷ lệ đóng góp (%) | Xác nhận (ký tên/ghi "Đồng ý") | Ngày |
|---|---:|---|---|
| Hồ Thị Gia Hân | | | |
| Trần Thị Lệ Hoa | | | |
| Đặng Minh Hiếu | | | |
| Nguyễn Hoàng Phương Ngân | | | |
| Hồ Vinh Quan | | (đã rời nhóm) | |
| **Tổng** | **100** | | |

## Phụ lục – Lệnh kiểm tra lại số liệu

```powershell
git log --all --no-merges --format="%an" | Group-Object | Sort-Object Count -Descending | Select-Object Count, Name
```

```powershell
git log --all --no-merges --author="Lệ Hoa" --format="%h %ad %s" --date=short
```
