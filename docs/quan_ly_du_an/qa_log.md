# Q&A LOG – Nhật ký hỏi đáp và quyết định – HRFlow

> **Mục đích:** ghi lại các câu hỏi nảy sinh trong quá trình làm dự án và câu trả lời hoặc quyết định đã chốt, để mọi quyết định đều có căn cứ và có người chịu trách nhiệm.
> **Phạm vi:** (1) câu hỏi nghiệp vụ và kỹ thuật trong nội bộ nhóm; (2) câu hỏi chuẩn bị xin ý kiến giảng viên.
> **Nguồn:** bảng quyết định DEC và vấn đề mở OPEN/SIM trong `docs/SRS.md`, `docs/payroll_rules.md`; lịch sử sửa đổi SRS; kế hoạch phân công ban đầu `Task.md` và bản phân công 17/11 `docs/phan_cong_hoan_thien.md` (hai file đã xóa khỏi repo ngày 30/11/2026; xem lại bằng `git show 14a0079:Task.md` và `git show fbc0a62:docs/phan_cong_hoan_thien.md`); commit trong Git.
> **Lưu ý:** ngày ở mỗi dòng là ngày quyết định được ghi vào tài liệu hoặc commit, không phải ngày đặt câu hỏi. Cột "Người ghi nhận" là người commit quyết định vào repo. Nhóm bổ sung tên người đặt câu hỏi nếu còn nhớ (lấy từ tin nhắn nhóm).

## 1. Quy trình hỏi đáp của nhóm

1. Thành viên gặp chỗ chưa rõ hoặc thấy code khác tài liệu thì **không tự quyết**, mà nêu câu hỏi trong nhóm chat và báo trưởng nhóm (quy tắc 4 trong `docs/phan_cong_hoan_thien.md`).
2. Trưởng nhóm đối chiếu ba tài liệu baseline. Nếu baseline đã có câu trả lời thì trả lời ngay. Nếu chưa có thì cả nhóm thống nhất phương án.
3. Quyết định ảnh hưởng yêu cầu được ghi thành mã **DEC-xx** trong SRS. Thay đổi lớn sau khi chốt được ghi là **change request**.
4. Câu hỏi mà nhóm không tự quyết được (pháp lý, tiêu chí chấm) được ghi là **OPEN/SIM** hoặc đưa vào danh sách hỏi giảng viên.

## 2. Nhật ký hỏi đáp nội bộ

| Mã | Ngày | Chủ đề | Câu hỏi | Trả lời / Quyết định | Người ghi nhận | Căn cứ |
|---|---|---|---|---|---|---|
| Q-01 | 18/09 | Quy trình Git | Làm trên nhánh nào, có cần Pull Request không? | Khởi tạo theo Git flow: `main` để nộp, `dev` để phát triển, nhánh `feature/issue-x` gộp qua Pull Request | Gia Hân | `a186be0`, PR #2 |
| Q-02 | 22/09 | Kiến trúc | Dùng công nghệ gì cho backend và CSDL? | Java/Spring Boot, PostgreSQL, Flyway; frontend React; chạy bằng Docker Compose | Gia Hân | `Task.md` mục Thành viên 1; `5239d53` |
| Q-03 | 07/10 | Thiết kế API | Frontend và backend làm song song thì thống nhất API thế nào? | Viết hợp đồng API trước trong `openapi-spec.yaml` (contract-first) | Gia Hân | `d949830` |
| Q-04 | 23/10 | Mô hình công ty | `Task.md` đề xuất 8 phòng ban, 40 người. Có giữ nguyên không? | Chốt HNQ Media theo `company_profile.md`; khi baseline khác `Task.md` thì theo baseline | Lệ Hoa | `df7ac33`, ghi chú đầu `Task.md` |
| Q-05 | 30/10 | Phân quyền | Chức danh (Giám đốc, Lead, Finance Manager) có phải là role riêng không? | Không. Chỉ 4 role nền tảng: Employee, Manager, HR, Admin. Chức danh, tuyến duyệt và grant là thuộc tính riêng (BR-01) | Nhóm | SRS 2.0 |
| Q-06 | 30/10 | Mã lỗi | Khi nào trả 403, khi nào trả 404? | 403 khi thiếu quyền chức năng; 404 khi bản ghi nằm ngoài phạm vi, để không lộ là bản ghi có tồn tại (DEC-01) | Nhóm | SRS 3.1 DEC-01 |
| Q-07 | 30/10 | Quyền lương | Có cấp quyền lương theo role không? | Không. Cấp grant riêng: HR `PREPARE`, Giám đốc `APPROVE`, Finance Manager `LOCK` (DEC-03) | Nhóm | SRS 3.1 DEC-03 |
| Q-08 | 30/10 | Tài khoản | Admin có tự tạo hồ sơ nhân sự và tự cấp grant không? | Không. HR xác nhận hồ sơ, Admin chỉ thực hiện tài khoản theo yêu cầu (DEC-04) | Nhóm | SRS 3.1 DEC-04 |
| Q-09 | 30/10 | Điều chỉnh lương | Ai duyệt khoản điều chỉnh sau khi khóa kỳ? | Giám đốc hoặc người được ủy quyền bằng văn bản; người tạo không tự duyệt (DEC-05) | Nhóm | SRS 3.1 DEC-05 |
| Q-10 | 30/10 | Phạm vi | Phần nào bắt buộc, phần nào là mở rộng? | Chốt danh sách MVP và ca kiểm thử bắt buộc tại SRS Mục 8.1; P05/P06, B07–B12, PM-13/PM-14 là mở rộng (DEC-07) | Nhóm | SRS 3.1 DEC-07 |
| Q-11 | 30/10 | Lương thực nhận | Trường `net_salary` mang nghĩa Net hay số tiền thực chi? | Mang nghĩa Payable; Net, thu hồi tạm ứng, hoàn chi lưu riêng (DEC-08) | Nhóm | SRS 3.1 DEC-08 |
| Q-12 | 30/10 | Tham số pháp lý | Thuế TNCN, bảo hiểm, lương tối thiểu vùng lấy theo luật thật hay giả định? | Dùng bộ tham số mô phỏng có nguồn, phiên bản, ngày hiệu lực, cờ xác minh. Chưa xác minh thì không tuyên bố tuân thủ pháp luật (SIM-01, OPEN-01…OPEN-04) | Nhóm | SRS 11.3; `payroll_rules.md` OPEN |
| Q-13 | 30/10 → 13/11 | Xung đột lợi ích | Giám đốc duyệt kỳ lương có lương của chính mình thì xử lý thế nào? | Bản 3.1 thêm trạng thái `CONFLICT_HOLD`. Bản 3.3 (13/11) bỏ trạng thái này: kỳ giữ `CALCULATED`, chặn duyệt bằng `409 CONFLICT_OF_INTEREST` tới khi có bản ghi quyết định xử lý (DEC-02, OPEN-05). Form ghi nhận quyết định làm ngày 22/11 | Gia Hân | SRS 3.3; `1274e49` |
| Q-14 | 03/11 | Mã yêu cầu | Chấm công QR/ảnh có tách mã FR riêng không? | Gộp mọi phương thức chấm công vào FR-07, đánh lại mã FR liền mạch FR-01…FR-33 (DEC-09) | Nhóm | SRS 3.2 |
| Q-15 | 13/11 | CSDL | Schema cũ V2–V15 không khớp `database_design.md`. Sửa file cũ hay làm mới? | Không sửa migration đã chạy. Thêm V16 xóa schema cũ, V17–V20 dựng lại theo thiết kế | Gia Hân | `703cdbc`; quy tắc 2 `phan_cong_hoan_thien.md` |
| Q-16 | 14/11 | Dữ liệu mẫu | 40 nhân viên có đủ để thử phân trang, báo cáo không? | Tăng lên 100 nhân viên (85 chính thức, 8 bán thời gian, 5 thử việc, 2 thực tập) | Lệ Hoa | `3fca897`; V21 |
| Q-17 | 17/11 | Cách làm việc | Có cần mỗi người một nhánh riêng không? | Không. Làm trực tiếp trên `dev`, chỉ sửa file trong khu vực mình, `git pull` trước khi làm, không `push --force`, không sửa migration cũ | Gia Hân | `docs/phan_cong_hoan_thien.md` mục 1 |
| Q-18 | 17/11 | Nhân sự nhóm | Hồ Vinh Quan rời nhóm, ai làm phần kiểm thử? | Trưởng nhóm làm kiểm thử tự động và CI; Minh Hiếu tái kiểm thử thủ công; mỗi người tự sửa lỗi trong khu vực của mình | Gia Hân | `sprint_plan.md` mục 5.4 (**nhóm xác nhận ngày chính xác**) |
| Q-19 | 21/11 | Chấm công | Nhân viên dùng điện thoại quét QR tại điểm chấm công rồi tự chụp ảnh thì dễ chấm hộ, và điện thoại cần HTTPS để mở camera. Có cách nào tốt hơn? | **Change request DEC-10:** máy chấm công đặt tại quầy quét QR cá nhân động trên điện thoại nhân viên, rồi chụp ảnh tại quầy. Thêm tài khoản thiết bị `KIOSK`, bỏ chức năng HR cấp QR và mã ngắn | Gia Hân | SRS 3.4; `b955c3c` |
| Q-20 | 21/11 | QR | Mã QR sống bao lâu? Quét lại ngay sau check-in thì sao? | QR sống 15 giây, dùng một lần; phiên quét 30 giây; quét lại trong 30 phút sau check-in trả `409 TOO_SOON_TO_CHECK_OUT` | Gia Hân | SRS FR-07 |
| Q-21 | 22/11 | Quyền Finance | Finance Manager chỉ có `LOCK` thì không xem được bảng lương để đối soát? | Cấp thêm grant `VIEW` cho Finance Manager (V25) | Gia Hân | `f76ba9a` |
| Q-22 | 28/11 | OT | OT kéo qua nửa đêm ghi vào ngày nào? | Tách theo từng ngày, giờ sau 00:00 thuộc ngày hôm sau (BUG-14) | Minh Hiếu | `239f417` |
| Q-23 | 28/11 | Điều chỉnh lương | Khoản điều chỉnh áp vào kỳ gốc hay kỳ sau? | Chỉ áp vào kỳ mở sau kỳ gốc; kỳ gốc giữ nguyên (BUG-04, BR-06) | Lệ Hoa | `5c7ce30` |
| Q-24 | 28/11 | Khấu trừ | Có cho nhập khoản phạt đi trễ không? | Không. Chặn các khoản khấu trừ bị cấm (BUG-05, BR-14) | Lệ Hoa | `5c22895` |
| Q-25 | 28/11 | Tham số thuế | Biểu thuế mới có ghi đè biểu cũ không? | Quản lý theo phiên bản và khoảng hiệu lực, không cho chồng hiệu lực (BUG-02, BUG-03) | Lệ Hoa | `257dce7`, `3bc153c` |
| Q-26 | 28/11 | Duyệt thay | Người duyệt chính vắng thì ai duyệt, ai được báo? | Chỉ người dự phòng đã chỉ định trước được duyệt; HR được thông báo khi đơn không có người duyệt (BUG-11, PM-16, PM-17) | Phương Ngân | `8f38563` |
| Q-27 | 29/11 | Nghỉ phép | Duyệt đơn nghỉ một cấp hay nhiều cấp? Quỹ phép năm bao nhiêu ngày? | Duyệt một cấp theo tuyến. Quỹ phép 12 ngày/năm, cộng 1 ngày cho mỗi đủ 5 năm thâm niên, tự cấp đầu năm | Gia Hân | `fbc0a62`; SRS FR-08, FR-28 |
| Q-28 | 29/11 | Chấm dứt hợp đồng | Chấm dứt hợp đồng với ngày ở tương lai có chuyển `TERMINATED` ngay không? | Không. Chỉ ghi nhận ngày và lý do, tác vụ hằng ngày chuyển trạng thái khi tới ngày | Gia Hân | `df51d5f`; SRS FR-05 mục 8 |
| Q-29 | 29/11 | Lương | Bán thời gian, thực tập có được để lương cơ bản bằng 0 không? | Không. Lương cơ bản phải lớn hơn 0 với mọi loại nhân viên | Gia Hân | `df51d5f`; SRS FR-05 mục 7 |
| Q-30 | 29/11 | Mã số thuế | Mã số thuế 13 số viết thế nào? | Chấp nhận 10 số, 13 số hoặc dạng `10 số-3 số`; giao diện và backend dùng chung một quy tắc | Gia Hân | `df51d5f`; SRS FR-33 |
| Q-31 | 29/11 | Email | Có gửi email thật không? | Có hàng đợi `email_log`; khi demo dùng Mailpit (hộp thư giả), cấu hình SMTP thật được | Gia Hân | `98784fb`; README |
| Q-32 | 29/11 | Xuất file | CSV mở bằng Excel bị lỗi font tiếng Việt? | Xuất file `.xlsx` thật; CSV thêm BOM | Gia Hân | `fb76e54` |
| Q-33 | 29/11 | Bảo mật | Giới hạn đăng nhập theo IP có bị vượt bằng header giả không? | Chỉ tin header từ proxy tin cậy (`HRFLOW_TRUSTED_PROXIES`), cổng backend chỉ mở trên `127.0.0.1` | Gia Hân | `df51d5f`; NFR-01 |
| Q-34 | 29/11 | Kiểm thử | Môn yêu cầu những loại kiểm thử nào, dự án đã đủ chưa? | Có đủ unit test (JUnit), kiểm thử API và luồng (bộ hồi quy Python), kiểm thử giao diện tự động (Playwright) và đo độ phủ (JaCoCo) | Gia Hân | `docs/test_report_final_2026-11-29.md` |
| Q-35 | 02/12 | Dữ liệu | Ảnh chấm công của nhiều nhân viên chiếm dung lượng thì xử lý thế nào? | Ảnh chỉ lưu 3 tháng (`ATTENDANCE_PHOTO_RETENTION_MONTHS`); job hằng đêm xóa nội dung ảnh quá hạn, giữ bản ghi công; không xóa ảnh của công `NEEDS_REVIEW` hoặc nghi vấn chưa đóng. Hướng mở rộng: object storage (MinIO/S3), cảnh báo dung lượng | Gia Hân | DEC-11; V30; `AttendancePhotoRetention` |
| Q-36 | 02/12 | Chống gian lận | Ai kiểm tra ảnh minh chứng, nếu người khác chấm hộ thì sao? | Không duyệt từng ảnh. HR hậu kiểm ngẫu nhiên theo % (khuyến nghị 2–5% mỗi tuần), ghi Đạt/Nghi vấn từng lượt, có lịch sử và báo cáo; QR động và ảnh chỉ làm khó và truy vết, không ngăn tuyệt đối. Không nhận diện khuôn mặt | Gia Hân | DEC-11; FR-07 |
| Q-37 | 02/12 | Bảo mật | Có cần giảm thời gian đăng xuất không? | Giao diện tự đăng xuất sau 15 phút không thao tác (cảnh báo 60 giây trước, cấu hình `VITE_IDLE_TIMEOUT_MINUTES`); token vẫn hết hạn tuyệt đối 60 phút; không áp dụng cho máy chấm công KIOSK | Gia Hân | DEC-11; NFR-01 |
| Q-38 | 02/12 | Tài khoản | Nhân viên quên mật khẩu thì xử lý thế nào? | Gặp HR để xác minh danh tính, HR tạo đề nghị, Admin đặt lại: mật khẩu tạm chỉ hiển thị cho Admin, buộc đổi ngay, thu hồi phiên cũ, có nhật ký. Admin không đặt lại trực tiếp tài khoản nhân viên (tách người xác minh và người thực thi). Hướng mở rộng: quên mật khẩu qua email | Gia Hân | DEC-11; FR-31 |
| Q-39 | 03/12 | Email | Giao diện Mailpit cho mọi người xem thư của nhau, có tách hộp thư riêng được không? | Có: trang Hộp thư trong HRFlow, backend đọc Mailpit và chỉ trả thư gửi tới email của người đăng nhập (thư người khác trả 404); cổng Mailpit 8025 chỉ mở cho máy chủ. Dùng mail thật thì mục Email mở webmail | Gia Hân | `d2fc60d`; README; OpenAPI 3.8.0 |

## 3. Câu hỏi xin ý kiến giảng viên

Nhóm soạn danh sách câu hỏi ngày **25/11/2026** (tài liệu "HRFlow – Tóm tắt dự án và câu hỏi xin ý kiến giảng viên"). Bảng ghi câu trả lời trong tài liệu đó **hiện vẫn để trống**. Nếu nhóm đã hỏi giảng viên (trên lớp, qua email hoặc nhóm lớp), điền câu trả lời vào cột "Ý kiến giảng viên". Câu nào chưa hỏi thì ghi "Chưa hỏi" và giữ cột "Phương án nhóm đã áp dụng".

| Mã | Nhóm câu hỏi | Câu hỏi | Phương án nhóm đề xuất | Ý kiến giảng viên | Ngày | Phương án nhóm đã áp dụng |
|---|---|---|---|---|---|---|
| GV-01 | Phạm vi | Phạm vi MVP hiện tại đã đủ cho đồ án chưa? Phần mở rộng (OT, báo cáo, Excel) có được cộng điểm không? | Giữ MVP ổn định, làm thêm báo cáo và Excel nếu còn thời gian | | | Đã làm cả MVP và phần mở rộng |
| GV-02 | Tiêu chí chấm | Điểm nặng ở tài liệu phân tích thiết kế, sản phẩm chạy được hay quy trình làm việc nhóm? | Ưu tiên kiểm thử và CI vì là phần yếu nhất lúc đó | | | Đã bổ sung kiểm thử, CI ngày 29/11 |
| GV-03 | Báo cáo | Báo cáo có mẫu bắt buộc, giới hạn số trang không? Có đưa nguyên SRS vào không? | Báo cáo tóm tắt, SRS đầy đủ để phụ lục | | | |
| GV-04 | Nghiệp vụ | Tham số thuế, bảo hiểm mô phỏng có được chấp nhận không, hay phải đúng luật 2026? | Giữ mô phỏng, ghi rõ nguồn, đánh dấu chưa xác minh pháp lý | | | Giữ mô phỏng (SIM-01) |
| GV-05 | Nghiệp vụ | Cách xử lý xung đột lợi ích Giám đốc (DEC-02) có hợp lý không? | Giữ cách hiện tại, đã có form ghi nhận quyết định | | | Giữ DEC-02 |
| GV-06 | Quản lý yêu cầu | Change request chấm công (DEC-10) trình bày thế nào trong báo cáo? | Một mục riêng: lý do, phạm vi ảnh hưởng, tài liệu đã cập nhật | | | |
| GV-07 | Kỹ thuật | Kiến trúc monolith Spring Boot chia module, OpenAPI contract-first đã ổn chưa? | – | | | |
| GV-08 | Bảo mật | JWT, RBAC 4 role, grant lương riêng, audit log đã đủ sâu chưa? | – | | | Bổ sung mã hóa AES-256-GCM, giới hạn IP |
| GV-09 | Kiểm thử | Yêu cầu tối thiểu về kiểm thử? Có cần báo cáo độ phủ không? | Thêm test phân quyền PM-xx, test tích hợp luồng lương, bật CI | | | Đã có 57 unit test, 877 ca hồi quy Python, 379 ca Playwright; độ phủ 90,3% |
| GV-10 | Demo | Demo trên máy nhóm bằng Docker được không? Thời lượng bao lâu? | Chạy Docker trên máy nhóm | | | |
| GV-11 | Demo | Demo theo kịch bản xuyên suốt hay từng module? | Kịch bản xuyên suốt | | | |
| GV-12 | Demo | Chấm công bằng camera mô phỏng một phần (SIM-03) có bị trừ điểm không? | Ghi rõ phần mô phỏng trong demo | | | |
| GV-13 | Đánh giá cá nhân | Điểm cá nhân dựa vào lịch sử commit, bảng phân công hay phần trình bày? | Có PCL kèm bằng chứng commit | | | Lập `pcl_personal_contribution_log.md` |

## 4. Vấn đề còn mở khi nộp bài

| Mã | Vấn đề | Cách nhóm xử lý trong sản phẩm |
|---|---|---|
| OPEN-01 | Địa bàn làm việc cụ thể để xác định vùng lương tối thiểu và trần BHTN | Lưu địa bàn trong hồ sơ, không hard-code "vùng I" |
| OPEN-02 | Toàn bộ tham số thuế TNCN 2026 và phương pháp khấu trừ theo loại hợp đồng | Bộ tham số mô phỏng có phiên bản; thiếu thì `NEEDS_REVIEW` |
| OPEN-03 | Căn cứ đóng từng quỹ bảo hiểm của từng loại nhân viên | Cờ tham gia riêng từng quỹ, HR xác nhận |
| OPEN-04 | Điều kiện thuế của từng loại phụ cấp, thưởng, hoàn chi | Mỗi khoản có mã phân loại thuế; chưa phân loại thì chặn duyệt |
| OPEN-05 | Biện pháp xử lý xung đột lợi ích khi Giám đốc duyệt lương mình | Chặn duyệt tới khi ghi nhận quyết định (DEC-02) |
| OPEN-06 | Căn cứ, thủ tục, giới hạn OT theo nhóm công việc | Giới hạn OT là tham số có hiệu lực, vượt thì cảnh báo |
| SIM-03 | Camera máy quầy chưa thử với thiết bị thật | Ghi rõ trong demo và báo cáo là phần đã kiểm thử bằng API và trình duyệt |
