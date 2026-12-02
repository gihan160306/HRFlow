# KẾ HOẠCH VÀ KẾT QUẢ 3 SPRINT – HRFlow

> **Thời gian dự án:** 07/09/2026 – 02/12/2026 (khoảng 12,5 tuần)
> **Khung làm việc:** Scrum, chia 3 sprint; công việc trong sprint theo dõi bằng bảng Kanban (`kanban_board.md`)
> **Nguồn số liệu:** lịch sử Git (98 commit), kế hoạch phân công ban đầu `Task.md` và bản phân công 17/11 `docs/phan_cong_hoan_thien.md` (hai file đã xóa khỏi repo ngày 30/11/2026; xem lại bằng `git show 14a0079:Task.md` và `git show fbc0a62:docs/phan_cong_hoan_thien.md`), các báo cáo kiểm thử trong `docs/`
> **Lưu ý:** tài liệu này được lập lại vào cuối dự án (30/11/2026) từ bằng chứng trong repo. Ngày bắt đầu, kết thúc sprint và việc đã làm lấy theo ngày commit. Phần ý kiến trong Retrospective là nhận xét rút ra từ dữ liệu; nhóm cần đọc lại và bổ sung ý kiến của từng người trước khi nộp.

## 1. Thành viên và vai trò

| Thành viên | Tài khoản Git | Vai trò Scrum | Vai trò kỹ thuật |
|---|---|---|---|
| Hồ Thị Gia Hân | `gihan160306`, `GiHan` | Product Owner, Scrum Master | Trưởng nhóm, backend, tích hợp, DevOps |
| Trần Thị Lệ Hoa | `Lệ Hoa` | Developer | Nghiệp vụ công ty, CSDL, báo cáo |
| Đặng Minh Hiếu | `Dang Minh Hieu` | Developer | Tính lương, chấm công/OT, tái kiểm thử |
| Nguyễn Hoàng Phương Ngân | `phnganxinh12`, `Phuong Ngan` | Developer | Giao diện, ma trận phân quyền |
| Hồ Vinh Quan | (không có commit trong repo) | Developer | Kiểm thử (tester). **Rời nhóm khoảng giữa tháng 11/2026** |

> Nhóm có 5 thành viên ở Sprint 1, Sprint 2 và nửa đầu Sprint 3. Từ khoảng giữa tháng 11 nhóm còn 4 thành viên. Phần việc kiểm thử của Quan được chia lại ở mục 4.4.

## 2. Tổng quan 3 sprint

| Sprint | Thời gian | Sprint Goal | Số người | SP hoàn thành (Done) | Bàn giao chính |
|---|---|---|---:|---:|---|
| Sprint 1 | 07/09 – 04/10/2026 (4 tuần) | Khởi tạo dự án và phân tích, thiết kế ban đầu | 5 | 6 | Repo, cấu trúc thư mục, sơ đồ luồng, Use Case, lớp, trạng thái, ERD |
| Sprint 2 | 05/10 – 01/11/2026 (4 tuần) | Chốt nghiệp vụ và dựng phiên bản chạy đầu tiên | 5 | 10 | SRS 1.0 → 3.1, hồ sơ công ty, ma trận quyền, quy tắc lương, khung backend/frontend, engine lương đầu tiên |
| Sprint 3 | 02/11 – 02/12/2026 (4,5 tuần) | Hoàn thiện toàn bộ chức năng MVP, kiểm thử, bàn giao | 5 → 4 | 271 (+10 SP chưa xong) | Web đầy đủ chức năng, kiểm thử tự động đạt 100% (57 unit test, 877 ca hồi quy, 357 ca Playwright), CI xanh, tài liệu đồng bộ |
| **Tổng** | | | | **287 / 297** | |

**Nhận xét về tốc độ (velocity):** số SP hoàn thành dồn vào Sprint 3. Lý do là Sprint 1 và Sprint 2 chủ yếu làm phân tích, thiết kế. Code viết ở Sprint 2 (22/10 và 28/10) là bản đầu; sau khi chốt baseline ngày 13/11, nhóm dựng lại CSDL và chỉnh code theo baseline, nên phần lớn User Story mới đạt "Done" ở Sprint 3. Nhóm rút kinh nghiệm việc này ở phần Retrospective.

**Định nghĩa hoàn thành (Definition of Done) áp dụng từ Sprint 3:**
1. Code đã đẩy lên `dev`, build backend và frontend không lỗi.
2. Chạy được trên Docker với dữ liệu mẫu.
3. Đúng ba tài liệu baseline (`company_profile.md`, `permission_matrix.md`, `payroll_rules.md`).
4. Có kiểm thử (unit test, test API hoặc kiểm tra thủ công có ghi nhận).
5. Tài liệu liên quan (SRS, OpenAPI, README) đã cập nhật nếu có thay đổi.

---

## 3. Sprint 1 – Khởi tạo và phân tích (07/09 – 04/10/2026)

### 3.1. Sprint Planning
- **Sprint Goal:** có repo chung, môi trường chạy được và bộ sơ đồ phân tích ban đầu để thống nhất nghiệp vụ.
- **User Story chọn vào sprint:** US-01, US-02, US-03, US-04.

### 3.2. Sprint Backlog và kết quả

| Công việc | US | Người làm | Ngày | Bằng chứng | Kết quả |
|---|---|---|---|---|---|
| Tạo repo, commit đầu tiên | US-01 | Lệ Hoa | 07/09 | `e986d51` | Done |
| Vẽ luồng chấm công, luồng nghỉ phép (drawio) | US-03 | Lệ Hoa | 17–18/09 | `d2aa78d` … `aff26da` (16 commit) | Done |
| Khởi tạo cấu trúc thư mục theo Git flow, PR #2 | US-01 | Gia Hân | 18/09 | `a186be0`, `bdbbcdf` | Done |
| README, `.gitignore`, `.env.example` | US-01 | Gia Hân | 18/09 | `1b903d3`, `6944a4a`, `ccf8cfa` | Done |
| Cấu hình backend, Docker, khung frontend | US-02 | Gia Hân | 21–22/09 | `f8f5721`, `5239d53` | Làm tiếp ở Sprint 2 |
| OpenAPI, database outline, ma trận RBAC bản nháp | US-06 | Gia Hân | 22/09 | `334962c` | Làm tiếp ở Sprint 2 |
| Tải lên tài liệu giai đoạn 1–6 (file zip) | US-04 | Phương Ngân | 22/09, xóa 26/09 | `9dca1ae`, `41d30e9` | Đưa vào thư mục dự án dạng file riêng |
| Use Case module 1 và 4, sơ đồ lớp module 1 và 4 | US-04 | Gia Hân | 25/09 | `3625b2c`, `c3d067b` | Done |
| Use Case module 2, sơ đồ lớp module 2 | US-04 | Minh Hiếu | 25–26/09 | `3a6ed42`, `3ec9db0`, `e60f93d` | Done |
| Sơ đồ lớp miền tổng quan | US-04 | Lệ Hoa | 27/09 | `2dbfd0d` | Done |
| Sơ đồ trạng thái | US-04 | Gia Hân | 03/10 | `31c91e7` | Done |
| ERD | US-04 | Lệ Hoa | 03/10 | `bf799d1` | Done (cập nhật lại ở Sprint 3) |
| Lập kế hoạch kiểm thử ban đầu | – | Vinh Quan | – | Không có trong repo | **Cần nhóm xác nhận** |

### 3.3. Sprint Review
- Bàn giao: repo có cấu trúc chuẩn, sơ đồ luồng chấm công và nghỉ phép, bộ Use Case và sơ đồ lớp theo module, sơ đồ trạng thái, ERD bản đầu.
- Chưa xong: môi trường Docker chạy đủ dịch vụ và tài liệu yêu cầu chính thức (SRS), chuyển sang Sprint 2.

### 3.4. Retrospective

| Tốt | Chưa tốt | Cải tiến cho Sprint 2 |
|---|---|---|
| Có sơ đồ luồng sớm, cả nhóm thống nhất được bức tranh chung | Nhiều commit nhỏ chỉ để sửa một file drawio, khó theo dõi | Gộp thay đổi thành commit có ý nghĩa, ghi rõ nội dung |
| Mỗi người vẽ một module, làm song song được | Chưa có tài liệu yêu cầu chính thức nên mỗi người hiểu nghiệp vụ hơi khác nhau | Viết SRS và chốt quy tắc lương ngay đầu Sprint 2 |
| | Có file tải lên nhầm dạng zip | Đưa tài liệu vào `docs/` dạng file đọc được |

---

## 4. Sprint 2 – Chốt nghiệp vụ và bản chạy đầu tiên (05/10 – 01/11/2026)

### 4.1. Sprint Planning
- **Sprint Goal:** có tài liệu yêu cầu và ba tài liệu baseline nghiệp vụ, dựng được bản backend/frontend chạy trên Docker và engine tính lương đầu tiên.
- **User Story chọn vào sprint:** US-02, US-05, US-06, US-07, US-08, US-12, US-14, US-23, US-30, US-31, US-34, US-37, US-49.

### 4.2. Sprint Backlog và kết quả

| Công việc | US | Người làm | Ngày | Bằng chứng | Kết quả |
|---|---|---|---|---|---|
| SRS bản đầu, quy tắc lương, cập nhật OpenAPI và ma trận RBAC | US-05, US-06 | Gia Hân | 07/10 | `c125cc6`, `d949830` | Done (bản 1.0) |
| Khung backend và frontend cho các module nhân sự, chấm công, nghỉ phép, OT, lương, phiếu lương | US-07, US-08, US-12, US-14, US-23, US-37 | Gia Hân | 22/10 | `f54a198` | Bản đầu, làm lại ở Sprint 3 |
| Sửa health check frontend trong Docker | US-02 | Gia Hân | 22/10 | `d1b5687` | Done |
| File phân công và hướng dẫn cài đặt | US-49 | Gia Hân | 22/10 | `df2c4ca` | Done (bản đầu) |
| Hồ sơ công ty HNQ Media, ánh xạ RBAC | US-05 | Lệ Hoa | 23/10 | `df7ac33`, `e06ac93` | Done |
| Engine tính lương đã kiểm chứng, khóa kỳ lương, unit test `PayrollCalculatorTest` | US-30, US-31, US-34, US-45 | Minh Hiếu | 28/10 | `dc4f795` (22 file) | Bản đầu, làm lại ở Sprint 3 |
| Chốt ma trận phân quyền, đối chiếu migration | US-05 | Phương Ngân | 28/10 | `32fa7e0` | Done |
| Gộp nhánh và cập nhật tài liệu nghiệp vụ | US-05 | Lệ Hoa | 29/10 | `5185b8b` | Done |
| SRS 2.0, 3.0, 3.1: chốt DEC-01 đến DEC-08 | US-06 | Nhóm | 30/10 | Lịch sử sửa đổi trong `SRS.md` | Done |
| Kiểm thử bản đầu | – | Vinh Quan | – | Không có trong repo | **Cần nhóm xác nhận** |

### 4.3. Sprint Review
- Bàn giao: ba tài liệu baseline đã chốt, SRS 3.1 có đủ quyết định DEC-01 đến DEC-08, bản backend/frontend đầu tiên chạy được trên Docker, engine lương có unit test.
- Phát hiện khi review: code viết ngày 22/10 chưa khớp hoàn toàn với baseline chốt cuối tháng 10 (bảng phân quyền, grant lương, cấu trúc bảng lương). Nhóm quyết định dựng lại CSDL theo `database_design.md` ở đầu Sprint 3.

### 4.4. Retrospective

| Tốt | Chưa tốt | Cải tiến cho Sprint 3 |
|---|---|---|
| Baseline nghiệp vụ rõ ràng, có mã DEC cho từng quyết định | Viết code trước khi baseline chốt nên phải làm lại | Chốt thiết kế CSDL trước, sau đó mới sửa code |
| Engine lương có unit test đối chiếu ví dụ tính tay | Commit dồn vào một vài ngày, một số thành viên rất ít commit | Chia việc theo khu vực code, mỗi người commit nhỏ và thường xuyên |
| Hướng dẫn cài đặt giúp mọi người chạy được dự án | Chưa có kiểm thử phân quyền và CI | Đưa kiểm thử và CI vào Sprint Backlog có người chịu trách nhiệm |

---

## 5. Sprint 3 – Hoàn thiện, kiểm thử và bàn giao (02/11 – 02/12/2026)

### 5.1. Sprint Planning
- **Sprint Goal:** web chạy được toàn bộ luồng MVP từ hồ sơ nhân sự → chấm công → nghỉ phép, OT → tính lương → duyệt, khóa → phiếu lương; có kiểm thử tự động và CI; tài liệu khớp với code.
- **User Story chọn vào sprint:** toàn bộ US còn lại của backlog (US-04, US-06 đến US-51).

### 5.2. Các mốc trong sprint

| Ngày | Sự kiện | Bằng chứng |
|---|---|---|
| 03/11 | SRS 3.2: gộp chấm công vào FR-07, đánh lại mã FR liền mạch (DEC-09) | `SRS.md` lịch sử sửa đổi |
| 05/11 | Cập nhật SRS | `5f53f52` |
| 13/11 | Thiết kế CSDL; SRS 3.3 đồng bộ baseline; dựng lại schema V16–V20 | `33ef1d0`, `34cb8ec`, `703cdbc` |
| 14/11 | Chỉnh backend theo schema mới; tăng quy mô công ty lên 100 nhân viên | `55c493c`, `3fca897` |
| 16–17/11 | Đồng bộ frontend, backend, CSDL; làm lại giao diện | `ac03909`, `2d9bf91` |
| **Khoảng giữa tháng 11** | **Hồ Vinh Quan rời nhóm. Nhóm lập lại kế hoạch (mục 5.4)** | `29e4018` (file phân công kiểm tra, 17/11) |
| 19/11 | Bổ sung file UML | `1948e73` |
| 21/11 | **Change request DEC-10:** đổi chấm công sang máy tại quầy quét QR cá nhân; SRS 3.4 | `14a0079`, `b955c3c` |
| 22/11 | PDF hợp đồng và phiếu lương, form xung đột lợi ích, grant VIEW cho Finance | `22b8464`, `1274e49`, `f76ba9a` |
| 25/11 | Soạn câu hỏi xin ý kiến giảng viên | `qa_log.md` mục 3 |
| 26/11 | Tái kiểm thử "Người 2": 38 ca, 29 đạt | `docs/test_report_person2_2026-11-26.md` |
| 28/11 | Sửa 15 lỗi BUG-01 đến BUG-15 và các lỗi ATT-03, KIO-02 | 18 commit của Phương Ngân, Lệ Hoa, Minh Hiếu |
| 29/11 | Kiểm thử toàn hệ thống, sửa lỗi; xuất Excel; email, mã hóa, Playwright, JaCoCo; CI | `93f382f` … `fbc0a62` |
| 30/11 | Đồng bộ OpenAPI (175 thao tác), vẽ lại UML; lập tài liệu quản lý dự án | `9bc7894`, `6f810cc` |
| 01–02/12 | Cập nhật báo cáo Word, chạy thử demo, merge `dev` vào `main`, nộp bài | Đang thực hiện |

### 5.3. Sprint Backlog và kết quả

| Nhóm công việc | US | Người làm chính | Bằng chứng | Kết quả |
|---|---|---|---|---|
| Dựng lại CSDL 52 bảng, trigger append-only, dữ liệu tham chiếu, seed | US-17, US-22, US-42 | Gia Hân | `703cdbc` | Done |
| Dữ liệu mẫu 100 nhân viên | US-17 | Lệ Hoa, Gia Hân | `3fca897`, V21 | Done |
| Xác thực, phân quyền, grant, tài khoản | US-07 đến US-11 | Gia Hân | `55c493c`, `ac03909` | Done |
| Tìm kiếm, lọc, phân trang tài khoản (BUG-01) | US-10 | Phương Ngân | `c765b1a` | Done |
| Hiển thị thời gian khóa tài khoản (BUG-15); đồng bộ ngày nghỉ việc với JWT (BUG-13) | US-07, US-15 | Phương Ngân | `690c903`, `c2c22a1` | Done |
| Validate ngày sinh, CCCD, MST, số điện thoại (BUG-12) | US-12, US-16 | Phương Ngân | `558dbcb`, `5a487ce` | Done |
| Chấm công tại quầy QR + KIOSK | US-18, US-19 | Gia Hân | `b955c3c` | Done |
| Đồng bộ điều chỉnh công và QR (ATT-03, KIO-02); tái kiểm thử | US-19, US-21, US-47 | Minh Hiếu | `ce74290` | Done |
| OT qua nửa đêm ghi theo từng ngày (BUG-14) | US-27 | Minh Hiếu | `239f417` | Done |
| Thông báo và duyệt thay người duyệt chính (BUG-11) | US-23, US-39 | Phương Ngân | `8f38563` | Done |
| Quản lý phiên bản biểu thuế (BUG-03); chặn chồng hiệu lực tham số lương (BUG-02) | US-33 | Lệ Hoa | `3bc153c`, `257dce7` | Done |
| Điều chỉnh chỉ áp vào kỳ sau kỳ gốc (BUG-04) | US-36 | Lệ Hoa | `5c7ce30` | Done |
| Chặn khoản khấu trừ bị cấm (BUG-05) | US-28 | Lệ Hoa | `5c22895` | Done |
| Bộ lọc năm và trạng thái kỳ lương (BUG-06); báo cáo và xuất CSV (BUG-08, BUG-09) | US-40 | Lệ Hoa | `7b36aa1`, `496824b` | Done |
| Thông báo lỗi ngày hiệu lực lương dễ hiểu (BUG-10) | US-43 | Phương Ngân | `5191c25` | Done |
| Cải tiến giao diện, nhóm menu sidebar | US-41 | Lệ Hoa | `5762ee0` | Done |
| PDF hợp đồng, phiếu lương; form xung đột lợi ích | US-14, US-35, US-37 | Gia Hân | `22b8464`, `1274e49` | Done |
| Xuất Excel bảng lương và báo cáo | US-40 | Gia Hân | `fb76e54` | Done |
| Validate form, trang quỹ phép, trang 403, bảo mật nginx | US-25, US-41 | Gia Hân | `8617ec9` | Done |
| Email, mã hóa CCCD/STK, OpenAPI 3.1, Playwright, JaCoCo | US-16, US-39, US-48 | Gia Hân | `98784fb` | Done |
| Bộ kiểm thử hồi quy API, CI GitHub Actions, báo cáo kiểm thử | US-46, US-48 | Gia Hân (nhận lại từ Vinh Quan) | `ae2fb69` | Done |
| Sửa 5 lỗi còn lại, đồng bộ tài liệu | US-14, US-16, US-42, US-07 | Gia Hân | `df51d5f`, `fbc0a62` | Done |
| UML vẽ lại, render PNG | US-04 | Gia Hân | `6f810cc` | Done |
| Báo cáo Word, tài liệu quản lý dự án | US-50 | Cả nhóm | – | In Progress |
| Chạy thử demo, merge `main`, nộp bài | US-51 | Cả nhóm | – | To Do |

### 5.4. Lập lại kế hoạch khi Hồ Vinh Quan rời nhóm

Theo `Task.md`, Quan ban đầu phụ trách tính lương; theo `docs/phan_cong_hoan_thien.md` (17/11), Quan phụ trách kiểm thử. Khi Quan rời nhóm khoảng giữa tháng 11, các việc kiểm thử được chia lại như sau:

| Việc của Quan theo kế hoạch 17/11 | Người nhận lại | Kết quả |
|---|---|---|
| Kế hoạch kiểm thử, danh sách test case | Gia Hân | Gộp vào các báo cáo kiểm thử 29/11 (`docs/test_report_full_2026-11-29.md`, `docs/test_report_final_2026-11-29.md`) |
| Unit test chấm công, phép năm, OT, khấu trừ, báo cáo, bổ sung `PayrollEngine` | Gia Hân (8 file test), Minh Hiếu (`OvertimeServiceTest`), Lệ Hoa (`DeductionPolicyTest`, `MiscControllerReportTest`) | 57 unit test đạt |
| Test phân quyền PM-01 đến PM-23 | Gia Hân | `test/regression/t1`–`t7` |
| Test tích hợp các luồng chính, test đồng thời | Gia Hân | `t7_flows.py` (338 ca) |
| CI GitHub Actions | Gia Hân | `.github/workflows/ci.yml`, CI #67 xanh |
| Kiểm thử giao diện thủ công theo ca | Minh Hiếu ("Người 2") | Báo cáo 26/11 và 28/11 |
| Ghi lỗi, kiểm tra lại sau khi sửa | Minh Hiếu, Phương Ngân, Lệ Hoa | 15 lỗi BUG-xx đã sửa ngày 28/11 |
| Playwright | Gia Hân | 357/357 ca đạt trong CI |

Tác động: khối lượng kiểm thử dồn về trưởng nhóm trong tuần cuối. Nhóm dùng thêm AI hỗ trợ viết test (xem `ai_audit_log.md`) và kiểm tra lại kết quả bằng cách chạy test thật trên Docker.

### 5.5. Sprint Review (dự kiến 01/12/2026)
- Bàn giao: toàn bộ chức năng MVP và phần mở rộng (OT, Sales, báo cáo, Excel, email) đã chạy; unit test 57/57, bộ hồi quy Python 877/877, Playwright 357/357; độ phủ 90,3%; OpenAPI khớp 185 thao tác (175 ngày 30/11, thêm API của DEC-11 ngày 02/12); CSDL 56 bảng, Flyway V1–V32.
- Còn lại: US-50 (báo cáo Word, chụp ảnh màn hình), US-51 (demo, merge `main`).
- Giới hạn đã biết: chưa thử camera thật ở máy quầy; email chỉ chạy qua Mailpit; chưa kiểm thử tải lớn; chỉ thử trên Chromium.

### 5.6. Retrospective (nhóm bổ sung ý kiến từng người)

| Tốt | Chưa tốt | Bài học |
|---|---|---|
| Có Definition of Done và baseline rõ nên việc sửa lỗi nhanh | Một thành viên rời nhóm giữa sprint, khối lượng kiểm thử dồn về cuối | Giao mỗi phần việc quan trọng cho 2 người (một chính, một dự phòng) |
| Ghi lỗi theo mã BUG-xx, mỗi commit sửa một lỗi, dễ truy vết | Change request chấm công (21/11) đến muộn, phải sửa SRS, CSDL, giao diện cùng lúc | Change request cần đánh giá tác động và hạn chót trước khi nhận |
| Kiểm thử tự động bắt được 2 lỗi thật (race condition đơn nghỉ, lỗi 500 quỹ phép) | Báo cáo Word không cập nhật song song với code | Cập nhật báo cáo theo từng sprint, không dồn đến tuần cuối |
| CI chạy tự động giúp phát hiện lỗi build ngay | Đóng góp commit không đều giữa các thành viên | Theo dõi PCL hằng tuần |

---

## 6. Theo dõi tiến độ (Burn-up theo Story Point)

Số SP hoàn thành cộng dồn tính theo ngày commit cuối của từng User Story:

| Mốc | SP hoàn thành cộng dồn | % backlog (297 SP) |
|---|---:|---:|
| Hết Sprint 1 (04/10) | 6 | 2% |
| Hết Sprint 2 (01/11) | 16 | 5% |
| 17/11 (sau khi dựng lại CSDL và làm lại giao diện) | 139 | 47% |
| 22/11 (sau change request chấm công) | 203 | 68% |
| 28/11 (sau đợt sửa 15 lỗi) | 240 | 81% |
| 30/11 | 287 | 97% |
| 02/12 (dự kiến nộp bài) | 297 | 100% |

> Các mốc 17/11, 22/11, 28/11 là ước tính theo nhóm commit lớn trong ngày; hai mốc cuối sprint lấy đúng từ bảng Sprint Backlog.
