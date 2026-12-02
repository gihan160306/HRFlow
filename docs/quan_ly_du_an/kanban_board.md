# BẢNG KANBAN – HRFlow

> Bảng Kanban dùng để theo dõi công việc **bên trong** mỗi sprint Scrum. Scrum cho nhịp làm việc (3 sprint), Kanban cho thấy mỗi việc đang ở bước nào và ai đang làm.
> Dữ liệu thẻ lấy từ `product_backlog_gherkin.md`. File `kanban_board.csv` cùng thư mục dùng để nhập vào GitHub Projects hoặc Trello, sau đó chụp ảnh bảng đưa vào báo cáo.

## 1. Quy tắc bảng

| Cột | Ý nghĩa | Điều kiện để chuyển sang cột tiếp theo | Giới hạn WIP |
|---|---|---|---|
| **Backlog** | User Story đã có trong Product Backlog, chưa chọn vào sprint | Được chọn trong Sprint Planning | – |
| **To Do** | Đã chọn vào sprint hiện tại, chưa ai bắt đầu | Có người nhận thẻ | – |
| **In Progress** | Đang code hoặc đang viết tài liệu | Đã push lên `dev`, build không lỗi | Tối đa 2 thẻ/người |
| **Review / Test** | Chờ kiểm thử và đối chiếu baseline | Đạt các Scenario Gherkin, có test hoặc ghi nhận kiểm thử | Tối đa 6 thẻ cả nhóm |
| **Done** | Đạt Definition of Done (`sprint_plan.md` mục 2) | – | – |

Mỗi thẻ ghi: mã US, tên ngắn, người làm, story point, nhãn Epic. Thẻ lỗi ghi mã BUG-xx, gắn vào US bị ảnh hưởng.

## 2. Ảnh chụp bảng theo thời gian

### 2.1. Cuối Sprint 1 (04/10/2026)

| Backlog | To Do | In Progress | Review / Test | Done |
|---|---|---|---|---|
| US-07 … US-51 (trừ các thẻ ở cột khác) | US-05 Baseline nghiệp vụ | US-02 Docker (Gia Hân) | US-04 UML, ERD (Gia Hân, Minh Hiếu, Lệ Hoa) | US-01 Khởi tạo repo |
| | | US-06 SRS, OpenAPI (Gia Hân) | | US-03 Sơ đồ luồng (Lệ Hoa) |

### 2.2. Cuối Sprint 2 (01/11/2026)

| Backlog | To Do | In Progress | Review / Test | Done |
|---|---|---|---|---|
| US-09, US-10, US-11, US-13, US-15 … US-22, US-24 … US-29, US-32, US-33, US-35, US-36, US-38 … US-48, US-50, US-51 | | US-06 SRS 3.1 → thiết kế CSDL (Gia Hân) | US-07, US-08 Đăng nhập, phân quyền bản đầu (Gia Hân) | US-01 |
| | | US-04 ERD cần cập nhật (Lệ Hoa) | US-12, US-14 Hồ sơ, hợp đồng bản đầu (Gia Hân) | US-02 |
| | | US-49 Hướng dẫn cài đặt (Gia Hân) | US-23 Nghỉ phép bản đầu (Gia Hân, Minh Hiếu) | US-03 |
| | | | US-30, US-31, US-34 Engine lương, khóa kỳ (Minh Hiếu) | US-05 |
| | | | US-37 Phiếu lương bản đầu | |

> Các thẻ ở cột Review/Test cuối Sprint 2 không đạt Definition of Done vì code chưa khớp baseline chốt ngày 30/10. Các thẻ này được kéo lại về In Progress đầu Sprint 3.

### 2.3. Giữa Sprint 3 (17/11/2026 – khi lập lại kế hoạch)

| Backlog | To Do | In Progress | Review / Test | Done |
|---|---|---|---|---|
| US-29 Sales | US-25 Quỹ phép HR (Phương Ngân) | US-18, US-19 Chấm công (Gia Hân) | US-07 … US-11 Xác thực, phân quyền | US-01 … US-06 |
| US-38 ESS | US-35 Xung đột lợi ích (Minh Hiếu, Phương Ngân) | US-13 Chức danh, lịch (Lệ Hoa) | US-12, US-14, US-15, US-16 Nhân sự | US-17 Dữ liệu mẫu |
| US-44 Tác vụ nền | US-40 Báo cáo, Excel (Minh Hiếu, Phương Ngân) | US-41 Giao diện (Phương Ngân) | US-20, US-22 Bảng công, lịch | US-49 Hướng dẫn |
| US-50, US-51 | US-46, US-48 Test, CI (**Vinh Quan → Gia Hân**) | US-31, US-33 Lương, thuế (Minh Hiếu) | US-23, US-24 Nghỉ phép | |
| | US-47 Tái kiểm thử (Minh Hiếu) | US-21, US-26, US-27 Điều chỉnh công, OT | US-30, US-34 Kỳ lương | |
| | US-11 Làm mới phiên (Phương Ngân) | US-28, US-36 Thu nhập, adjustment (Lệ Hoa) | US-37 Phiếu lương | |
| | US-39 Email, US-42, US-43 | US-45 Unit test | US-32 OT | |

> Ngày 21/11 có change request DEC-10: thẻ US-18, US-19 được viết lại theo luồng máy chấm công tại quầy.

### 2.4. Hiện tại (30/11/2026)

| Backlog | To Do | In Progress | Review / Test | Done |
|---|---|---|---|---|
| (ngoài phạm vi) File chuyển khoản ngân hàng | US-51 Kịch bản demo, merge `main`, nộp bài (cả nhóm) | US-50 Báo cáo Word, chụp ảnh màn hình, tài liệu quản lý dự án (cả nhóm) | | US-01 … US-49 (49 thẻ, 287 SP) |
| (ngoài phạm vi) Nhận diện khuôn mặt | | | | |
| (ngoài phạm vi) 2FA | | | | |

### 2.5. Thẻ lỗi đã đi qua bảng (Sprint 3)

| Mã | Mô tả ngắn | US | Người sửa | Ngày Done | Commit |
|---|---|---|---|---|---|
| BUG-01 | Thiếu tìm kiếm, lọc, phân trang tài khoản | US-10 | Phương Ngân | 28/11 | `c765b1a` |
| BUG-02 | Tham số lương chồng hiệu lực | US-33 | Lệ Hoa | 28/11 | `257dce7` |
| BUG-03 | Chưa quản lý phiên bản, hiệu lực biểu thuế | US-33 | Lệ Hoa | 28/11 | `3bc153c` |
| BUG-04 | Điều chỉnh áp vào cả kỳ gốc | US-36 | Lệ Hoa | 28/11 | `5c7ce30` |
| BUG-05 | Nhập được khoản khấu trừ bị cấm | US-28 | Lệ Hoa | 28/11 | `5c22895` |
| BUG-06 | Thiếu bộ lọc năm, trạng thái kỳ lương | US-40 | Lệ Hoa | 28/11 | `7b36aa1` |
| BUG-08, BUG-09 | Báo cáo chưa đủ, xuất CSV lỗi | US-40 | Lệ Hoa | 28/11 | `496824b` |
| BUG-10 | Lỗi ngày hiệu lực lương khó hiểu | US-43 | Phương Ngân | 28/11 | `5191c25` |
| BUG-11 | Thiếu thông báo, duyệt thay người duyệt chính | US-23 | Phương Ngân | 28/11 | `8f38563` |
| BUG-12 | Thiếu validate ngày sinh, CCCD, MST, SĐT | US-12 | Phương Ngân | 28–29/11 | `558dbcb`, `5a487ce` |
| BUG-13 | Ngày nghỉ việc chưa đồng bộ với JWT | US-15 | Phương Ngân | 28/11 | `c2c22a1` |
| BUG-14 | OT qua nửa đêm ghi sai ngày | US-27 | Minh Hiếu | 28/11 | `239f417` |
| BUG-15 | Không hiện thời gian khóa tài khoản | US-07 | Phương Ngân | 28/11 | `690c903` |
| ATT-03, KIO-02 | Điều chỉnh công và QR chưa đồng bộ | US-19, US-21 | Minh Hiếu | 28/11 | `ce74290` |
| CON-03 | Hai đơn nghỉ trùng ngày gửi đồng thời đều được nhận | US-23 | Gia Hân | 29/11 | `98784fb` |
| LV-40 | Điều chỉnh quỹ phép cho nhân viên không tồn tại trả 500 | US-25 | Gia Hân | 29/11 | `98784fb` |
| 5 lỗi cuối | Chấm dứt HĐ tương lai, lương 0, MST 13 số, lọc audit, giả mạo IP | US-07, US-14, US-16, US-42 | Gia Hân | 29/11 | `df51d5f` |

> BUG-07 không có commit sửa riêng trong repo; nhóm kiểm tra lại trong file "HRFlow – Phân công kiểm thử.pdf" xem lỗi này đã gộp vào lỗi khác hay đóng vì không phải lỗi.

## 3. Cách dựng bảng thật để chụp ảnh cho báo cáo

**GitHub Projects (khuyến nghị, gắn được với repo):**
1. Vào repo trên GitHub → tab **Projects** → **New project** → chọn mẫu **Board**.
2. Đổi tên các cột thành: Backlog, To Do, In Progress, Review / Test, Done.
3. Thêm các trường tùy chỉnh: `Sprint` (S1, S2, S3), `Story Point` (số), `Epic` (chữ), `Priority` (Must/Should/Could).
4. Bấm **⋯ → Import** (hoặc tạo nhanh bằng cách dán từng dòng tiêu đề) từ file `kanban_board.csv`.
5. Lọc theo `Sprint` để chụp từng sprint; chụp thêm một ảnh toàn bảng hiện tại.

**Trello:** tạo board 5 cột, dùng Power-Up "CSV Import" hoặc tạo thẻ bằng cách dán nhiều dòng tiêu đề vào ô "Add a card" (Trello tự tách mỗi dòng thành một thẻ).
