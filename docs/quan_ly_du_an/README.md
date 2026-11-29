# Tài liệu quản lý dự án – HRFlow

Thư mục này gom các tài liệu quản lý dự án nộp kèm đồ án cuối kỳ (hạn nộp **02/12/2026**).

| File | Nội dung |
|---|---|
| [product_backlog_gherkin.md](product_backlog_gherkin.md) | Product Backlog: 12 Epic, 51 User Story, ưu tiên MoSCoW, story point, tiêu chí chấp nhận viết bằng Gherkin |
| [sprint_plan.md](sprint_plan.md) | 3 sprint: Sprint Goal, Sprint Backlog, Review, Retrospective; lập lại kế hoạch khi một thành viên rời nhóm; burn-up |
| [kanban_board.md](kanban_board.md) | Quy tắc bảng Kanban, trạng thái bảng ở 4 thời điểm, thẻ lỗi, cách dựng bảng trên GitHub Projects/Trello |
| [kanban_board.csv](kanban_board.csv) | Dữ liệu 51 thẻ để nhập vào GitHub Projects hoặc Trello |
| [qa_log.md](qa_log.md) | 34 câu hỏi – quyết định nội bộ, 13 câu hỏi xin ý kiến giảng viên, các vấn đề còn mở |
| [pcl_personal_contribution_log.md](pcl_personal_contribution_log.md) | Đóng góp từng thành viên kèm mã commit, bảng thống nhất tỷ lệ đóng góp |
| [ai_audit_log.md](ai_audit_log.md) | Quy tắc dùng AI, nhật ký dùng AI của từng thành viên, cách kiểm soát rủi ro |

## Các tài liệu liên kết với nhau thế nào

```
Product Backlog (US + Gherkin) ──chọn vào──> Sprint 1, 2, 3 ──theo dõi trên──> Bảng Kanban
        │                                          │
        ├─ thắc mắc nghiệp vụ, quyết định ──> Q&A log (và bảng DEC trong SRS)
        ├─ ai làm US nào, bằng chứng ──────> PCL
        └─ US nào có dùng AI hỗ trợ ───────> AI Audit Log
```

## Cách lập tài liệu

Tài liệu được lập ngày 30/11/2026 từ các bằng chứng có trong repo: lịch sử Git (98 commit), `docs/SRS.md`, kế hoạch phân công ban đầu `Task.md` và bản phân công 17/11 `docs/phan_cong_hoan_thien.md` (hai file đã xóa khỏi repo ngày 30/11/2026; xem lại bằng `git show 14a0079:Task.md` và `git show fbc0a62:docs/phan_cong_hoan_thien.md`) và các báo cáo kiểm thử. Ngày, người làm và mã commit đều kiểm tra lại được bằng `git log`. Bản nháp được soạn với sự hỗ trợ của AI, xem dòng G-23 trong `ai_audit_log.md`.

## Việc cả nhóm cần làm trước khi nộp

- [ ] Mỗi người đọc phần của mình trong PCL, bổ sung việc không thể hiện qua commit, điền "Tự đánh giá".
- [ ] Mỗi người tự khai phần dùng AI trong `ai_audit_log.md` mục 3.2–3.4 (không dùng thì ghi rõ là không dùng).
- [ ] Gia Hân điền cột "Đã tự sửa gì" cho các dòng G-01 đến G-23.
- [ ] Xác nhận ngày chính xác Hồ Vinh Quan rời nhóm và đóng góp của Quan trước khi rời (PCL mục 6).
- [ ] Điền ý kiến giảng viên vào `qa_log.md` mục 3 nếu đã hỏi.
- [ ] Bổ sung ý kiến từng người vào phần Retrospective của 3 sprint.
- [ ] Họp thống nhất tỷ lệ đóng góp (PCL mục 7).
- [ ] Nhập `kanban_board.csv` vào GitHub Projects, chụp ảnh bảng đưa vào báo cáo.
- [ ] Sửa báo cáo Word mục 2.1: nhóm làm Scrum với **3 sprint, mỗi sprint khoảng 4 tuần**, công việc theo dõi bằng bảng Kanban (báo cáo hiện ghi "sprint 2 tuần" và "chọn Scrum thay cho Kanban").
