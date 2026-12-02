# AI AUDIT LOG – Nhật ký sử dụng AI – HRFlow

> **Mục đích:** khai báo minh bạch việc dùng công cụ AI trong dự án: dùng vào việc gì, AI tạo ra gì, và nhóm đã kiểm chứng, chỉnh sửa ra sao.
> **Nguyên tắc:** AI là công cụ hỗ trợ. Thành viên dùng AI chịu trách nhiệm hiểu, kiểm tra và giải thích được mọi kết quả đưa vào sản phẩm.
> **Cập nhật:** 30/11/2026.

## 1. Quy tắc dùng AI của nhóm

1. Không đưa dữ liệu cá nhân thật, mật khẩu, khóa bí mật vào AI. Dữ liệu trong dự án là dữ liệu giả lập của HNQ Media.
2. Quyết định nghiệp vụ (chính sách lương, phân quyền, phạm vi) do nhóm chốt trong ba tài liệu baseline. AI chỉ được đề xuất, không tự quyết.
3. Code do AI viết phải được chạy thử trên Docker, qua build và kiểm thử trước khi commit.
4. Commit có phần lớn code do AI viết thì ghi dòng `Co-Authored-By` hoặc ghi vào nhật ký này.
5. Tài liệu do AI soạn phải được đọc lại, đối chiếu với code và CSDL thật, sửa chỗ sai trước khi nộp.
6. Mỗi thành viên tự khai phần của mình ở mục 3.

## 2. Tổng hợp

| Thành viên | Công cụ | Số phiên / lần dùng | Mảng dùng AI |
|---|---|---:|---|
| Hồ Thị Gia Hân | Claude Code (ứng dụng Claude trên máy tính), Claude Docs | 34 phiên Claude Code (13/11 – 30/11) | Rà soát tài liệu, CSDL, backend, frontend, chấm công tại quầy, dữ liệu demo, kiểm thử, báo cáo, UML, tài liệu quản lý dự án |
| Trần Thị Lệ Hoa | … | … | … |
| Đặng Minh Hiếu | … | … | … |
| Nguyễn Hoàng Phương Ngân | … | … | … |
| Hồ Vinh Quan | … | … | (đã rời nhóm; nhóm ghi nếu biết) |

Số phiên của Gia Hân lấy từ lịch sử phiên Claude Code lưu trên máy của Gia Hân cho thư mục dự án. Trước ngày 13/11 không có phiên Claude Code nào cho dự án trên máy này. Nếu trước đó có dùng công cụ AI khác (ChatGPT, Gemini, Copilot…), Gia Hân bổ sung vào mục 3.1.

## 3. Nhật ký chi tiết

Cột "Kiểm chứng" ghi bằng chứng hiện có trong repo cho thấy kết quả đã được chạy thử hoặc đối chiếu. Người dùng AI bổ sung cột "Đã tự sửa gì" cho từng dòng.

### 3.1. Hồ Thị Gia Hân

| # | Ngày | Công cụ | Mục đích | Yêu cầu chính (tóm tắt) | AI tạo ra | Kiểm chứng | Đã tự sửa gì |
|---|---|---|---|---|---|---|---|
| G-01 | 13/11 | Claude Code | Rà soát tài liệu | Sau khi chốt `company_profile`, `permission_matrix`, `payroll_rules`, liệt kê chỗ xung đột ở các file còn lại theo nhóm frontend, backend, CSDL | Danh sách mâu thuẫn giữa baseline và SRS, thiết kế CSDL, OpenAPI | Nhóm đối chiếu và sửa thành SRS 3.3, `database_design.md` (`34cb8ec`) | |
| G-02 | 13–16/11 | Claude Code | Thiết kế, viết migration CSDL | Tạo `payroll_grant`, thu hồi grant Admin, seed grant theo DEC-03, trigger chặn sửa audit log… | Migration V16–V20 (52 bảng, trigger, dữ liệu tham chiếu, seed) | Commit `703cdbc` có ghi `Co-Authored-By: Claude`; Flyway chạy được trên Docker; ghi chú trong commit rằng backend chưa cập nhật theo schema mới | |
| G-03 | 13–16/11 | Claude Code | Backend phân quyền | `PayrollAccess` đọc `payroll_grant`, Admin không xem dữ liệu nhạy cảm, thống nhất mã lỗi 401/403/404/409/422 | Sửa các service, controller, security | Commit `55c493c`; các ca PM-xx trong bộ hồi quy đạt (29/11) | |
| G-04 | 16/11 | Claude Code | Đồng bộ code | Kiểm tra frontend đã khớp baseline, CSDL, backend chưa; sửa cho thống nhất | Sửa frontend, backend | Commit `ac03909`, `2d9bf91` | |
| G-05 | 16/11 | Claude Code | Đánh giá tiến độ | Kiểm tra chức năng nào xong, chưa xong; đánh giá chi tiết từng chức năng thành bảng | Bảng đánh giá mức hoàn thành | Dùng để lập `docs/phan_cong_hoan_thien.md` (`29e4018`, 17/11) | |
| G-06 | 17/11 | Claude Code | Báo cáo cuối kỳ | Dựa trên mẫu báo cáo môn học, đề xuất cấu trúc, hình cần có và viết báo cáo; thêm mục lục, danh mục bảng biểu | Bản nháp báo cáo Word | Gia Hân đọc lại; bản v2 lưu ở `docs/BaoCao_CuoiKi_CNPM_HRFlow_v2.docx` | |
| G-07 | 19–21/11 | Claude Code | Sơ đồ UML | Vẽ các sơ đồ UML, chèn hình vào Word, lưu mã PlantUML vào repo, viết cụ thể hơn (ví dụ lý do chọn Scrum) | File `.puml`, ảnh PNG, nội dung báo cáo bổ sung | Commit `1948e73`; vẽ lại và render ngày 30/11 (`6f810cc`) | |
| G-08 | 21/11 | Claude Code | Change request chấm công | Phân tích và hiện thực luồng máy quét tại quầy lễ tân: nhân viên hiện QR, máy quầy quét rồi chụp ảnh | Phân tích tác động, code backend, frontend, cập nhật SRS 3.4 | Commit `14a0079`, `b955c3c`; bộ test KIOSK 35/35 đạt; tái kiểm thử của Minh Hiếu (26/11, 28/11) | |
| G-09 | 21/11 | Claude Code | Đánh giá, tra cứu | Đánh giá phần trăm hoàn thành; liệt kê tài khoản demo và quyền của từng tài khoản | Bảng tài khoản, bảng mức hoàn thành | Bảng tài khoản đối chiếu với README mục tài khoản demo | |
| G-10 | 21–22/11 | Claude Code | Giao diện | Bộ lọc nhân sự mặc định theo phòng ban của Manager; bỏ chức năng không dùng được khỏi dashboard; định dạng ngày dd/mm/yy | Sửa frontend | Commit `22b8464` | |
| G-11 | 21–22/11 | Claude Code | Dữ liệu demo | Tạo dữ liệu lương đa dạng 3 tháng trước để demo phiếu lương | Migration dữ liệu demo lương, `DemoPayrollHistorySeeder` | Migration V23; commit `22b8464` | |
| G-12 | 21–22/11 | Claude Code | Phiếu lương, hợp đồng PDF | Làm phiếu lương đẹp có logo; cho nhân viên xem hợp đồng bản PDF | Mẫu PDF phiếu lương, PDF hợp đồng | Commit `22b8464`; kiểm tra PDF hiển thị tiếng Việt (báo cáo kiểm thử 29/11) | |
| G-13 | 22/11 | Claude Code | Xung đột lợi ích | Form ghi nhận quyết định xử lý xung đột lợi ích kỳ lương Giám đốc | Banner cảnh báo, form nhập quyết định | Commit `1274e49` có ghi `Co-Authored-By: Claude` | |
| G-14 | 21–22/11 | Claude Code | Hỗ trợ vận hành | Xử lý lỗi Docker (container mồ côi); cách thử luồng quét QR → chụp ảnh; xóa dữ liệu chấm công thử nghiệm; hỏi cách deploy miễn phí | Hướng dẫn, lệnh | Chỉ tham khảo; không deploy lên server | |
| G-15 | 22/11 | Claude Code | Phân công kiểm thử | Soạn bảng phân công kiểm tra chi tiết cho 4 thành viên dạng todo list | Bảng phân công kiểm thử | Nhóm xác nhận bảng này có phải là file "HRFlow – Phân công kiểm thử.pdf" mà báo cáo tái kiểm thử 26/11 dùng làm nguồn ca kiểm thử không | |
| G-16 | 25/11 | Claude Code, Claude Docs | Chuẩn bị hỏi giảng viên | Nên hỏi giảng viên những gì về dự án | Tài liệu "HRFlow – Tóm tắt dự án và câu hỏi xin ý kiến giảng viên" | Danh sách câu hỏi ở `qa_log.md` mục 3 | |
| G-17 | 27/11 | Claude Code | Quy trình kiểm thử | Đang kiểm thử theo file phân công, bước tiếp theo là gì; tìm lại một phần tài liệu bị mất | Hướng dẫn các bước | – | |
| G-18 | 28/11 | Claude Code | Tự học | Tài liệu giải thích chi tiết toàn bộ web; giải thích CSDL, migration, Flyway; góp ý bố cục sidebar | Tài liệu giải thích | Dùng để học và chuẩn bị bảo vệ | |
| G-19 | 29/11 | Claude Code | Kiểm thử toàn hệ thống | Kiểm tra từng chức năng, lập bảng việc đã kiểm tra và kết quả | Bộ kiểm thử hồi quy `test/regression/` t1–t8, báo cáo kiểm thử, các bản sửa lỗi | Commit `93f382f`, `ae2fb69`, `98784fb`, `df51d5f`, `076ed91`; bộ hồi quy Python 877/877, unit test 57/57, Playwright 357/357 đạt; CI #67 xanh; độ phủ 90,3% | |
| G-20 | 29/11 | Claude Code | Kiểm tra code của thành viên | Kiểm tra lại các lỗi thành viên báo đã sửa xem có đúng không | Kết quả kiểm tra lại | Báo cáo kiểm thử cuối 29/11 | |
| G-21 | 29/11 | Claude Code | Tự học | Hướng dẫn vẽ lại và giải thích các UML; các loại kiểm thử bắt buộc là gì | Giải thích | Dùng để học và chuẩn bị bảo vệ | |
| G-22 | 29–30/11 | Claude Code | Đồng bộ tài liệu | Đồng bộ SRS, README, hướng dẫn cài đặt, OpenAPI với code thật | Bản cập nhật tài liệu | Commit `fbc0a62`, `9bc7894` (OpenAPI 175 thao tác khớp code) | |
| G-23 | 30/11 | Claude Code | Tài liệu quản lý dự án | Rà soát việc còn thiếu; giải thích Kanban, sprint, Q&A log, PCL, AI Audit Log; soạn đầy đủ các phần này | Thư mục `docs/quan_ly_du_an/` (backlog Gherkin, 3 sprint, Kanban, Q&A log, PCL, nhật ký này) dựng từ lịch sử Git, SRS và các báo cáo | Số commit, ngày, mã commit đối chiếu bằng `git log`; câu thông báo lỗi trong Gherkin đối chiếu với code. **Cả nhóm cần đọc lại và bổ sung các ô để trống** | |
| G-24 | 03/12 | Claude Code | Hộp thư email riêng | Sửa phần Mailpit để mỗi người chỉ xem được thư của mình; rà soát và cập nhật tài liệu liên quan | API `/mailbox/*`, trang Hộp thư, cấu hình Docker, unit test; cập nhật OpenAPI, phân quyền, UML, báo cáo | Chạy thật trên Docker: nv009 chỉ thấy thư của mình, thư gửi `nv0090` không lọt vào, mở thư người khác trả 404, không token trả 401; unit test đạt. Commit `d2fc60d` | |

### 3.2. Trần Thị Lệ Hoa (tự khai)

| # | Ngày | Công cụ | Mục đích | Yêu cầu chính (tóm tắt) | AI tạo ra | Kiểm chứng | Đã tự sửa gì |
|---|---|---|---|---|---|---|---|
| H-01 | | | | | | | |
| H-02 | | | | | | | |

> Nếu không dùng AI, ghi: "Không sử dụng công cụ AI trong dự án."

### 3.3. Đặng Minh Hiếu (tự khai)

| # | Ngày | Công cụ | Mục đích | Yêu cầu chính (tóm tắt) | AI tạo ra | Kiểm chứng | Đã tự sửa gì |
|---|---|---|---|---|---|---|---|
| M-01 | | | | | | | |
| M-02 | | | | | | | |

### 3.4. Nguyễn Hoàng Phương Ngân (tự khai)

| # | Ngày | Công cụ | Mục đích | Yêu cầu chính (tóm tắt) | AI tạo ra | Kiểm chứng | Đã tự sửa gì |
|---|---|---|---|---|---|---|---|
| N-01 | | | | | | | |
| N-02 | | | | | | | |

### 3.5. Hồ Vinh Quan

Đã rời nhóm khoảng giữa tháng 11/2026. Nhóm ghi lại nếu biết Quan có dùng AI cho phần việc đã bàn giao.

## 4. Những việc nhóm không giao cho AI

- Chốt chính sách lương, phân quyền và phạm vi dự án trong ba tài liệu baseline và bảng DEC.
- Quyết định nhận change request chấm công tại quầy (DEC-10).
- Chia lại công việc khi một thành viên rời nhóm.
- Thống nhất tỷ lệ đóng góp cá nhân (`pcl_personal_contribution_log.md` mục 7).

## 5. Đánh giá rủi ro và cách kiểm soát

| Rủi ro | Cách nhóm kiểm soát |
|---|---|
| AI viết code sai nghiệp vụ | Đối chiếu với baseline; unit test so với ví dụ tính tay P01–P08 trong `payroll_rules.md` |
| AI tạo tài liệu không khớp code | Đồng bộ tài liệu với code và CSDL thật (`fbc0a62`); OpenAPI đếm lại số thao tác khớp code (`9bc7894`) |
| Thành viên không hiểu phần code do AI viết | Phiên tự học G-18, G-21; chuẩn bị giải thích cho buổi bảo vệ |
| Lộ dữ liệu nhạy cảm | Chỉ dùng dữ liệu giả lập; file `.env` không đưa lên Git |
| AI báo cáo kết quả kiểm thử sai | Chạy lại test thật trên Docker và CI; số liệu lấy từ kết quả chạy, không lấy từ lời mô tả |
