# PRODUCT BACKLOG – HRFlow (User Story + tiêu chí chấp nhận Gherkin)

> **Dự án:** HRFlow – Hệ thống quản lý nhân sự và tính lương tự động cho HNQ Media
> **Product Owner:** Hồ Thị Gia Hân (trưởng nhóm)
> **Nguồn yêu cầu:** `docs/SRS.md` bản 3.5 (bảng ánh xạ FR → US ở Mục 12.5) (FR-01…FR-33, BR-01…BR-30, PM-01…PM-23), `company_profile.md`, `permission_matrix.md`, `payroll_rules.md`
> **Cập nhật:** 30/11/2026 · Hạn nộp: 02/12/2026

## 1. Cách đọc tài liệu

- Mỗi **User Story (US)** viết theo mẫu: *Là* [vai trò], *tôi muốn* [chức năng], *để* [lợi ích].
- **Tiêu chí chấp nhận** viết bằng **Gherkin**. Từ khóa giữ tiếng Anh (`Feature`, `Scenario`, `Given`, `When`, `Then`, `And`, `But`) để chạy được với các công cụ BDD như Cucumber. Nội dung viết tiếng Việt.
- **Ưu tiên (MoSCoW):** `Must` = bắt buộc cho MVP · `Should` = nên có · `Could` = có thì tốt · `Won't` = ngoài phạm vi đợt này.
- **Story point (SP):** ước lượng độ phức tạp theo dãy Fibonacci (1, 2, 3, 5, 8, 13).
- **Sprint:** S1 (07/09–04/10), S2 (05/10–01/11), S3 (02/11–02/12). Xem `sprint_plan.md`.
- **Trạng thái:** `Done` = đã có code, đã kiểm thử, đã merge vào `dev` · `In Progress` · `To Do`.
- Mỗi Gherkin Scenario tương ứng một hoặc nhiều ca kiểm thử trong `test/regression/` hoặc `backend/src/test/`. Cột "Truy vết" ghi mã FR/BR/PM liên quan.

## 2. Danh sách Epic

| Epic | Tên | Số US | Tổng SP |
|---|---|---:|---:|
| EP-01 | Nền tảng, hạ tầng và tài liệu phân tích | 6 | 29 |
| EP-02 | Xác thực, phân quyền, tài khoản | 5 | 31 |
| EP-03 | Hồ sơ nhân sự và cơ cấu tổ chức | 6 | 29 |
| EP-04 | Chấm công tại quầy và bảng công | 5 | 34 |
| EP-05 | Nghỉ phép và quỹ phép | 3 | 18 |
| EP-06 | Tăng ca (OT) | 2 | 13 |
| EP-07 | Thu nhập khác và Sales | 2 | 10 |
| EP-08 | Kỳ lương và tính lương | 7 | 52 |
| EP-09 | Phiếu lương, ESS, thông báo, báo cáo | 5 | 26 |
| EP-10 | Audit, xử lý lỗi, tác vụ nền | 3 | 13 |
| EP-11 | Kiểm thử, CI và chất lượng | 4 | 29 |
| EP-12 | Bàn giao và demo | 3 | 13 |
| **Tổng** | | **51** | **297** |

## 3. Bảng Product Backlog

Thứ tự trong bảng là thứ tự ưu tiên. Cột "Phụ trách" ghi người làm chính và người hỗ trợ, lấy theo lịch sử commit và các file phân công (`Task.md`, `docs/phan_cong_hoan_thien.md`).

| Mã | User Story (rút gọn) | Epic | Ưu tiên | SP | Sprint | Phụ trách | Truy vết | Trạng thái |
|---|---|---|---|---:|---|---|---|---|
| US-01 | Khởi tạo repo, cấu trúc thư mục, Git flow | EP-01 | Must | 3 | S1 | Gia Hân, Lệ Hoa | – | Done |
| US-02 | Môi trường Docker (DB, backend, frontend) | EP-01 | Must | 5 | S1→S2 | Gia Hân | NFR-08 | Done |
| US-03 | Sơ đồ luồng nghiệp vụ chấm công, nghỉ phép | EP-01 | Must | 3 | S1 | Lệ Hoa | FR-07, FR-08 | Done |
| US-04 | Sơ đồ Use Case, lớp, trạng thái, ERD | EP-01 | Must | 8 | S1→S3 | Gia Hân, Minh Hiếu, Lệ Hoa | – | Done |
| US-05 | Hồ sơ công ty, ma trận quyền, quy tắc lương (baseline) | EP-01 | Must | 5 | S2 | Lệ Hoa, Phương Ngân, Minh Hiếu, Gia Hân | BR-01…BR-30 | Done |
| US-06 | SRS, thiết kế CSDL, OpenAPI | EP-01 | Must | 5 | S2→S3 | Gia Hân | FR-01…FR-33 | Done |
| US-07 | Đăng nhập, đăng xuất, khóa tạm khi sai nhiều lần | EP-02 | Must | 8 | S2→S3 | Gia Hân | FR-01, NFR-01, PM-01, PM-18 | Done |
| US-08 | Phân quyền theo 4 role và phạm vi own/team/company | EP-02 | Must | 8 | S2→S3 | Gia Hân | FR-02, PM-02, PM-03, PM-15 | Done |
| US-09 | Grant lương VIEW/PREPARE/APPROVE/LOCK | EP-02 | Must | 5 | S3 | Gia Hân | FR-32, BR-03, BR-04, PM-05…PM-08, PM-20 | Done |
| US-10 | Admin quản trị tài khoản (tạo, khóa, đổi role) | EP-02 | Must | 5 | S3 | Gia Hân, Phương Ngân | FR-31, DEC-04, PM-19 | Done |
| US-11 | Đổi mật khẩu, chính sách mật khẩu, làm mới phiên, tự đăng xuất sau 15 phút không thao tác, quên mật khẩu qua HR xác minh – Admin đặt lại | EP-02 | Should | 5 | S3 | Gia Hân, Phương Ngân | FR-01, FR-31, NFR-01, DEC-11, PM-24, PM-25 | Done |
| US-12 | HR tạo/sửa hồ sơ nhân viên, tìm kiếm, lọc | EP-03 | Must | 5 | S2→S3 | Gia Hân, Lệ Hoa | FR-03, PM-11 | Done |
| US-13 | Phòng ban, chức danh, quản lý trực tiếp | EP-03 | Must | 5 | S3 | Lệ Hoa, Gia Hân | FR-04 | Done |
| US-14 | Hợp đồng, lương có hiệu lực, cảnh báo sắp hết hạn | EP-03 | Must | 8 | S2→S3 | Gia Hân, Lệ Hoa | FR-05, FR-25 | Done |
| US-15 | Onboarding, offboarding (nghỉ việc theo ngày hiệu lực) | EP-03 | Must | 3 | S3 | Gia Hân, Phương Ngân | FR-06, BR-19, PM-18 | Done |
| US-16 | Hồ sơ thuế, bảo hiểm; mã hóa CCCD, số tài khoản | EP-03 | Must | 5 | S3 | Gia Hân, Phương Ngân | FR-33, NFR-01 | Done |
| US-17 | Dữ liệu mẫu 100 nhân viên HNQ Media | EP-03 | Must | 3 | S3 | Lệ Hoa, Gia Hân | `company_profile.md` | Done |
| US-18 | Nhân viên hiện QR cá nhân động trên điện thoại | EP-04 | Must | 5 | S3 | Gia Hân | FR-07, DEC-10 | Done |
| US-19 | Máy quầy (KIOSK) quét QR và chụp ảnh minh chứng; ảnh lưu 3 tháng; HR hậu kiểm ngẫu nhiên | EP-04 | Must | 13 | S3 | Gia Hân, Minh Hiếu | FR-07, BR-10, DEC-11, PM-21…PM-23, PM-26, PM-27 | Done |
| US-20 | Bảng công tính trễ/sớm theo lịch cá nhân | EP-04 | Must | 5 | S2→S3 | Gia Hân | FR-07, FR-29, BR-09 | Done |
| US-21 | Điều chỉnh công có minh chứng, Manager duyệt | EP-04 | Must | 5 | S3 | Gia Hân, Minh Hiếu | FR-10 | Done |
| US-22 | Lịch làm việc, ngày lễ, chốt công | EP-04 | Must | 6 | S3 | Gia Hân, Lệ Hoa | FR-29, FR-30, BR-23 | Done |
| US-23 | Nhân viên gửi đơn nghỉ phép, duyệt một cấp theo tuyến | EP-05 | Must | 8 | S2→S3 | Minh Hiếu, Gia Hân | FR-08, BR-11, PM-04, PM-16, PM-17 | Done |
| US-24 | Quỹ phép năm tự cấp (12 ngày + 1 ngày/5 năm) | EP-05 | Must | 5 | S3 | Gia Hân | FR-28, BR-26 | Done |
| US-25 | HR xem và điều chỉnh quỹ phép toàn công ty | EP-05 | Should | 5 | S3 | Gia Hân, Phương Ngân | FR-28 | Done |
| US-26 | Lịch OT, đăng ký, duyệt | EP-06 | Should | 5 | S2→S3 | Minh Hiếu, Gia Hân | FR-09, BR-12 | Done |
| US-27 | Xác nhận giờ OT thực tế, OT qua nửa đêm | EP-06 | Should | 8 | S3 | Minh Hiếu, Gia Hân | FR-09, FR-15, BR-13 | Done |
| US-28 | Phụ cấp, thưởng, khấu trừ có căn cứ | EP-07 | Must | 5 | S3 | Gia Hân, Lệ Hoa | FR-11, BR-14 | Done |
| US-29 | Doanh thu Sales, KPI, hoa hồng | EP-07 | Could | 5 | S3 | Gia Hân | FR-12, BR-15, BR-16 | Done |
| US-30 | Tạo kỳ lương, kiểm tra dữ liệu trước khi tính | EP-08 | Must | 5 | S2→S3 | Minh Hiếu, Gia Hân | FR-13, BR-08 | Done |
| US-31 | Tính lương theo công (H_std, H_paid) | EP-08 | Must | 13 | S2→S3 | Minh Hiếu, Gia Hân | FR-14, FR-27, BR-09, BR-18 | Done |
| US-32 | Tính tiền OT và làm đêm | EP-08 | Should | 8 | S3 | Minh Hiếu, Gia Hân | FR-15 | Done |
| US-33 | Bảo hiểm và thuế TNCN theo tham số hiệu lực | EP-08 | Must | 8 | S2→S3 | Minh Hiếu, Lệ Hoa | FR-16, FR-23, BR-17 | Done |
| US-34 | Duyệt, khóa kỳ, ghi nhận đã trả | EP-08 | Must | 8 | S2→S3 | Minh Hiếu, Gia Hân | FR-17, BR-04, BR-05, BR-28 | Done |
| US-35 | Xử lý xung đột lợi ích khi kỳ có lương Giám đốc | EP-08 | Must | 5 | S3 | Gia Hân | DEC-02, BR-21, PM-09 | Done |
| US-36 | Adjustment sau khóa kỳ | EP-08 | Must | 5 | S3 | Gia Hân, Lệ Hoa | FR-24, BR-25, DEC-05 | Done |
| US-37 | Phiếu lương PDF, nhân viên chỉ xem của mình | EP-09 | Must | 5 | S2→S3 | Phương Ngân, Gia Hân | FR-18, PM-02 | Done |
| US-38 | Cổng tự phục vụ nhân viên (ESS) | EP-09 | Should | 3 | S3 | Phương Ngân, Gia Hân | FR-19 | Done |
| US-39 | Thông báo trong ứng dụng và email | EP-09 | Should | 5 | S3 | Gia Hân, Phương Ngân | FR-20 | Done |
| US-40 | Dashboard, báo cáo, xuất Excel/CSV | EP-09 | Should | 8 | S3 | Lệ Hoa, Gia Hân | FR-21, PM-19 | Done |
| US-41 | Giao diện thống nhất, responsive, menu theo quyền | EP-09 | Should | 5 | S3 | Phương Ngân, Lệ Hoa, Gia Hân | NFR-07 | Done |
| US-42 | Audit log append-only, lọc theo người thực hiện | EP-10 | Must | 5 | S3 | Gia Hân | FR-22, BR-20, PM-12 | Done |
| US-43 | Mã lỗi thống nhất, thông báo lỗi tiếng Việt | EP-10 | Must | 3 | S3 | Gia Hân, Phương Ngân | FR-26, DEC-01, BR-30 | Done |
| US-44 | Tác vụ định kỳ hằng ngày | EP-10 | Should | 5 | S3 | Gia Hân | FR-25 | Done |
| US-45 | Unit test engine lương, chấm công, phép | EP-11 | Must | 8 | S2→S3 | Minh Hiếu, Gia Hân | NFR-06 | Done |
| US-46 | Bộ kiểm thử hồi quy API và phân quyền | EP-11 | Must | 8 | S3 | Gia Hân (nhận lại từ Vinh Quan) | PM-01…PM-23 | Done |
| US-47 | Tái kiểm thử thủ công, ghi và sửa lỗi | EP-11 | Must | 8 | S3 | Minh Hiếu, Phương Ngân, Lệ Hoa, Gia Hân | – | Done |
| US-48 | CI GitHub Actions, Playwright, đo độ phủ | EP-11 | Must | 5 | S3 | Gia Hân | NFR-06 | Done |
| US-49 | Hướng dẫn cài đặt, README | EP-12 | Must | 3 | S2→S3 | Gia Hân | NFR-08 | Done |
| US-50 | Báo cáo cuối kỳ và tài liệu quản lý dự án | EP-12 | Must | 5 | S3 | Cả nhóm | – | In Progress |
| US-51 | Kịch bản demo, merge `dev` vào `main`, nộp bài | EP-12 | Must | 5 | S3 | Cả nhóm | – | To Do |
| – | Xuất file chuyển khoản ngân hàng | – | Won't | – | – | – | SRS 1.2 | Ngoài phạm vi |
| – | Nhận diện khuôn mặt khi chấm công | – | Won't | – | – | – | FR-07 | Ngoài phạm vi |
| – | Xác thực hai lớp (2FA) | – | Won't | – | – | – | – | Ngoài phạm vi |

## 4. User Story chi tiết và tiêu chí chấp nhận Gherkin

### EP-01 – Nền tảng, hạ tầng và tài liệu phân tích

#### US-01 – Khởi tạo dự án
*Là* trưởng nhóm, *tôi muốn* có một repo chung với cấu trúc thư mục và quy tắc nhánh rõ ràng, *để* các thành viên làm song song mà không ghi đè code của nhau.

```gherkin
Feature: Khởi tạo repo dự án

  Scenario: Cấu trúc thư mục chuẩn
    Given repo HRFlow đã được tạo trên GitHub
    When thành viên clone repo về máy
    Then có đủ các thư mục backend, frontend, database, docs, test
    And có file .gitignore và .env.example, không có file .env thật

  Scenario: Làm việc theo nhánh
    Given nhánh main là nhánh nộp bài và dev là nhánh phát triển
    When thành viên đẩy code
    Then code được đẩy lên dev hoặc nhánh feature rồi tạo Pull Request
    And không ai dùng git push --force lên dev hoặc main
```

#### US-02 – Môi trường Docker
*Là* thành viên nhóm, *tôi muốn* chạy toàn bộ hệ thống bằng một lệnh, *để* không phải cài thủ công PostgreSQL, Java và Node.

```gherkin
Feature: Chạy hệ thống bằng Docker Compose

  Scenario: Khởi động từ đầu
    Given máy đã cài Docker Desktop và có file .env từ .env.example
    When chạy "docker compose up -d --build"
    Then các container db, backend, frontend và mailpit đều ở trạng thái healthy
    And Flyway chạy hết migration V1 đến V28 không lỗi
    And trang http://localhost:3000 hiện màn hình đăng nhập

  Scenario: Dựng lại cơ sở dữ liệu sạch
    Given hệ thống đang chạy với dữ liệu đã bị sửa khi kiểm thử
    When chạy "docker compose down -v" rồi "docker compose up -d"
    Then dữ liệu mẫu 100 nhân viên được nạp lại như ban đầu
```

#### US-03 – Sơ đồ luồng nghiệp vụ
*Là* người phân tích nghiệp vụ, *tôi muốn* vẽ luồng chấm công và nghỉ phép, *để* cả nhóm hiểu thống nhất trước khi thiết kế.

```gherkin
Feature: Sơ đồ luồng nghiệp vụ

  Scenario: Có luồng chấm công và nghỉ phép
    Given nhóm đã khảo sát quy trình nhân sự của HNQ Media
    When mở thư mục docs/architecture
    Then có sơ đồ luồng chấm công và luồng nghỉ phép dạng drawio
    And mỗi luồng thể hiện tác nhân, bước xử lý và điểm rẽ nhánh duyệt hoặc từ chối
```

#### US-04 – Sơ đồ UML và ERD
*Là* thành viên nhóm, *tôi muốn* có sơ đồ Use Case, lớp, tuần tự, trạng thái và ERD, *để* thiết kế CSDL và API thống nhất với nghiệp vụ.

```gherkin
Feature: Bộ sơ đồ thiết kế

  Scenario: Đủ loại sơ đồ
    When mở thư mục docs/uml
    Then có sơ đồ use case, class, sequence, state, activity và erd ở dạng PlantUML
    And có ảnh PNG đã render để chèn vào báo cáo

  Scenario: ERD khớp CSDL thật
    Given CSDL đã chạy migration mới nhất
    When so sánh bảng trong ERD với bảng thật trong PostgreSQL
    Then tên bảng, khóa chính và khóa ngoại trong ERD khớp với CSDL
```

#### US-05 – Baseline nghiệp vụ
*Là* Product Owner, *tôi muốn* chốt hồ sơ công ty, ma trận quyền và quy tắc lương, *để* mọi thành viên code theo cùng một bộ quy tắc.

```gherkin
Feature: Chốt baseline nghiệp vụ

  Scenario: Ba tài liệu đã chốt
    When mở docs/company_profile.md, docs/permission_matrix.md và docs/payroll_rules.md
    Then mỗi tài liệu có trạng thái "đã chốt" và ngày chốt
    And công ty có 100 nhân viên thuộc 7 phòng ban

  Scenario: Có mâu thuẫn giữa tài liệu và code
    Given một thành viên phát hiện code khác với payroll_rules.md
    When thành viên ghi nhận mâu thuẫn
    Then nhóm hỏi trưởng nhóm và ghi quyết định vào bảng DEC của SRS hoặc Q&A log
    But thành viên không tự sửa quy tắc trong code
```

#### US-06 – SRS, thiết kế CSDL và OpenAPI
*Là* lập trình viên, *tôi muốn* có SRS, thiết kế CSDL và hợp đồng API viết trước, *để* frontend và backend phát triển song song.

```gherkin
Feature: Tài liệu đặc tả và hợp đồng API

  Scenario: SRS đầy đủ mã yêu cầu
    When mở docs/SRS.md
    Then có FR-01 đến FR-33 liền mạch, mỗi FR có tác nhân, luồng, ngoại lệ và tiêu chí nghiệm thu
    And có ma trận truy vết FR với ca kiểm thử PM

  Scenario: OpenAPI khớp với code
    When đối chiếu docs/openapi-spec.yaml với các controller của backend
    Then số thao tác API trong spec bằng số endpoint thật (185 thao tác, 151 đường dẫn)
```

### EP-02 – Xác thực, phân quyền, tài khoản

#### US-07 – Đăng nhập và phiên làm việc
*Là* người dùng, *tôi muốn* đăng nhập bằng email và mật khẩu, *để* dùng các chức năng theo quyền của mình.

```gherkin
Feature: Đăng nhập

  Scenario: Đăng nhập đúng
    Given tài khoản HR nv004@hnqmedia.com đang hoạt động
    When người dùng nhập đúng email và mật khẩu
    Then hệ thống trả access token và refresh token
    And giao diện chỉ hiện menu phù hợp với role HR

  Scenario: Sai mật khẩu không lộ thông tin
    When người dùng nhập sai mật khẩu
    Then hệ thống báo "Email hoặc mật khẩu không đúng"
    And không cho biết email đó có tồn tại hay không

  Scenario: Khóa tạm sau 5 lần sai
    Given người dùng đã nhập sai mật khẩu 4 lần liên tiếp
    When người dùng nhập sai lần thứ 5
    Then tài khoản bị khóa tạm 15 phút
    And giao diện hiện thời điểm được mở khóa

  Scenario: Gọi API không có token
    When gọi một API được bảo vệ mà không gửi token
    Then hệ thống trả 401

  Scenario: Tài khoản đã nghỉ việc
    Given nhân viên NV050 đã nghỉ việc theo ngày hiệu lực
    When NV050 đăng nhập
    Then hệ thống từ chối đăng nhập
    And lịch sử chấm công, phiếu lương của NV050 vẫn còn

  Scenario: Giả mạo IP để vượt giới hạn đăng nhập
    Given một IP đã vượt 50 lần đăng nhập sai trong 15 phút
    When kẻ tấn công gửi header X-Forwarded-For giả từ ngoài proxy tin cậy
    Then hệ thống vẫn trả 429 TOO_MANY_ATTEMPTS
```

#### US-08 – Phân quyền theo role và phạm vi dữ liệu
*Là* quản trị hệ thống, *tôi muốn* mỗi người chỉ thấy dữ liệu trong phạm vi của mình, *để* bảo vệ thông tin nhân sự và lương.

```gherkin
Feature: Phân quyền và phạm vi dữ liệu

  Scenario: Nhân viên xem hồ sơ người khác
    Given nhân viên A đã đăng nhập
    When A gọi API xem hồ sơ của nhân viên B
    Then hệ thống trả 404 và không trả dữ liệu của B

  Scenario: Manager xem ngoài team
    Given Lead phòng Content đã đăng nhập
    When Lead xem danh sách nhân sự
    Then bộ lọc mặc định là phòng Content
    And Lead không xem được nhân viên phòng Sales

  Scenario: Gửi employee_id của người khác
    Given nhân viên A đã đăng nhập
    When A tạo đơn nghỉ phép và gửi kèm employee_id của B
    Then đơn được tạo cho A hoặc hệ thống trả 422
    And không có đơn nào được tạo cho B

  Scenario: Ẩn nút không chưa đủ
    Given nhân viên không có quyền duyệt đơn
    When nhân viên gọi trực tiếp API duyệt đơn
    Then hệ thống trả 403 dù giao diện đã ẩn nút
```

#### US-09 – Grant quyền lương
*Là* chủ doanh nghiệp, *tôi muốn* quyền lương cấp riêng cho từng người, *để* tách bạch người lập, người duyệt và người khóa bảng lương.

```gherkin
Feature: Grant quyền lương

  Background:
    Given HR có grant PREPARE, Giám đốc có grant APPROVE, Finance Manager có grant VIEW và LOCK

  Scenario: Admin không xem được lương
    Given Admin không có grant VIEW
    When Admin mở trang bảng lương
    Then hệ thống trả 403

  Scenario: Người lập không tự duyệt
    Given HR đã tính lương kỳ 10/2026
    When chính HR đó gọi API duyệt kỳ
    Then hệ thống trả 403
    And ghi một security event vào audit log

  Scenario: Có APPROVE nhưng không có LOCK
    Given kỳ 10/2026 ở trạng thái APPROVED
    When Giám đốc gọi API khóa kỳ
    Then hệ thống trả 403

  Scenario: Grant hết hạn
    Given grant VIEW của một người đã hết hạn hôm qua
    When người đó mở bảng lương
    Then hệ thống trả 403
```

#### US-10 – Quản trị tài khoản
*Là* Admin, *tôi muốn* tạo, khóa, mở và đổi role tài khoản theo yêu cầu của HR, *để* quản lý truy cập hệ thống.

```gherkin
Feature: Quản trị tài khoản

  Scenario: Tạo tài khoản cho nhân viên mới
    Given HR đã tạo hồ sơ nhân viên mới
    When Admin tạo tài khoản với một role nền tảng
    Then tài khoản được tạo với mật khẩu khởi tạo phải đổi ở lần đăng nhập đầu
    And thao tác được ghi audit log

  Scenario: Tìm kiếm và phân trang
    Given có hơn 100 tài khoản
    When Admin tìm theo email hoặc lọc theo role
    Then danh sách chỉ hiện tài khoản khớp và có phân trang

  Scenario: Admin tự cấp grant lương
    When Admin cố cấp grant APPROVE cho chính mình
    Then hệ thống từ chối
```

#### US-11 – Mật khẩu và làm mới phiên
*Là* người dùng, *tôi muốn* đổi mật khẩu an toàn và không bị đăng xuất đột ngột, *để* làm việc liên tục.

```gherkin
Feature: Mật khẩu và phiên

  Scenario: Mật khẩu yếu
    When người dùng đổi sang mật khẩu "12345678"
    Then hệ thống báo mật khẩu cần tối thiểu 10 ký tự, có chữ hoa, chữ thường, số và ký tự đặc biệt

  Scenario: Access token hết hạn
    Given access token đã hết hạn nhưng refresh token còn hạn
    When giao diện gọi API và nhận 401
    Then giao diện tự xin token mới rồi gọi lại API
    And người dùng không bị đưa về trang đăng nhập

  Scenario: Đổi mật khẩu thì thu hồi phiên cũ
    Given người dùng đăng nhập trên hai máy
    When người dùng đổi mật khẩu trên máy thứ nhất
    Then token trên máy thứ hai không dùng được nữa

  Scenario: Tự đăng xuất khi không thao tác
    Given người dùng đang đăng nhập và không thao tác trong 14 phút
    Then giao diện cảnh báo "Phiên làm việc sắp hết" và đếm ngược 60 giây
    When người dùng vẫn không thao tác đến phút thứ 15
    Then hệ thống đăng xuất, thu hồi token và trang đăng nhập nêu lý do không thao tác
    But màn hình máy chấm công KIOSK không bị đăng xuất theo cách này

  Scenario: Quên mật khẩu – HR xác minh, Admin đặt lại
    Given nhân viên A quên mật khẩu và đến gặp HR
    When HR đối chiếu giấy tờ và tạo đề nghị đặt lại mật khẩu cho A kèm ghi chú xác minh
    Then đề nghị ở trạng thái PENDING và Admin nhận thông báo
    When Admin xử lý đề nghị
    Then hệ thống sinh mật khẩu tạm chỉ hiển thị một lần cho Admin
    And A bị buộc đổi mật khẩu ở lần đăng nhập đầu và các phiên cũ bị thu hồi
    And việc đặt lại được ghi nhật ký

  Scenario Outline: Tách trách nhiệm khi đặt lại mật khẩu
    When <người thực hiện> <hành động>
    Then hệ thống trả <kết quả>

    Examples:
      | người thực hiện | hành động                                              | kết quả                       |
      | Admin           | đặt lại trực tiếp mật khẩu tài khoản của nhân viên     | 422 RESET_REQUEST_REQUIRED    |
      | HR              | đề nghị đặt lại mật khẩu cho chính mình                | 403 SELF_RESET_REQUEST        |
      | HR              | tự xử lý đề nghị đặt lại mật khẩu                      | 403                           |
      | Manager         | tạo đề nghị đặt lại mật khẩu                           | 403                           |
```

### EP-03 – Hồ sơ nhân sự và cơ cấu tổ chức

#### US-12 – Hồ sơ nhân viên
*Là* HR, *tôi muốn* tạo, sửa, tìm kiếm và lọc hồ sơ nhân viên, *để* quản lý nhân sự thay cho bảng tính.

```gherkin
Feature: Hồ sơ nhân viên

  Scenario: Tạo hồ sơ hợp lệ
    When HR tạo hồ sơ với đủ trường bắt buộc
    Then hồ sơ được lưu với trạng thái Onboarding
    And thao tác được ghi audit log

  Scenario: Trùng mã nhân viên
    Given đã có nhân viên mã NV001
    When HR tạo hồ sơ mới cũng mã NV001
    Then hệ thống từ chối và báo mã đã tồn tại

  Scenario Outline: Kiểm tra định dạng dữ liệu
    When HR nhập <trường> là "<giá trị>"
    Then hệ thống báo lỗi "<thông báo>" bằng tiếng Việt

    Examples:
      | trường        | giá trị     | thông báo                         |
      | số điện thoại | 12345       | Số điện thoại không hợp lệ (ví dụ 0901234567) |
      | CCCD          | 0790        | Số CCCD/CMND phải gồm 12 (hoặc 9) chữ số |
      | mã số thuế    | 12345678901 | Mã số thuế phải gồm 10 hoặc 13 chữ số |
      | ngày sinh     | 2030-01-01  | Ngày sinh không được ở trong tương lai |

  Scenario: Lọc danh sách
    When HR lọc theo phòng ban "Content" và trạng thái "Active"
    Then danh sách chỉ hiện nhân viên Content đang làm việc, có phân trang
```

#### US-13 – Phòng ban, chức danh, quản lý trực tiếp
*Là* HR, *tôi muốn* quản lý phòng ban, chức danh và quan hệ quản lý theo ngày hiệu lực, *để* hệ thống xác định đúng team và tuyến duyệt.

```gherkin
Feature: Cơ cấu tổ chức

  Scenario: Thêm và sửa chức danh
    When HR thêm chức danh "Content Specialist" vào phòng Content
    Then chức danh xuất hiện trong danh mục và dùng được khi tạo hợp đồng

  Scenario: Ngừng hoạt động phòng ban còn nhân viên
    Given phòng ban X còn nhân viên đang làm việc
    When HR ngừng hoạt động phòng ban X
    Then hệ thống từ chối và báo phòng còn nhân viên

  Scenario: Không cho vòng quản lý
    Given A là quản lý trực tiếp của B
    When HR đặt B làm quản lý trực tiếp của A
    Then hệ thống từ chối
```

#### US-14 – Hợp đồng và lương có hiệu lực
*Là* HR, *tôi muốn* quản lý hợp đồng và mức lương theo khoảng hiệu lực, *để* mỗi kỳ lương dùng đúng mức lương tại thời điểm đó.

```gherkin
Feature: Hợp đồng lao động

  Scenario: Hai hợp đồng chồng thời gian
    Given nhân viên A có hợp đồng từ 01/01/2026 đến 31/12/2026
    When HR tạo hợp đồng mới cho A từ 01/06/2026
    Then hệ thống từ chối vì chồng thời gian

  Scenario: Lương cơ bản bằng 0
    When HR tạo hợp đồng thực tập với lương cơ bản 0
    Then hệ thống trả 422 "Lương cơ bản phải lớn hơn 0"

  Scenario: Chấm dứt hợp đồng ngày tương lai
    Given hôm nay là 29/11/2026
    When HR chấm dứt hợp đồng của A với ngày 15/12/2026
    Then hợp đồng vẫn giữ trạng thái hiện tại
    And đến ngày 15/12/2026 tác vụ hằng ngày chuyển hợp đồng sang TERMINATED

  Scenario: Cảnh báo sắp hết hạn
    Given hợp đồng của A hết hạn sau 20 ngày
    When HR mở danh sách hợp đồng hoặc dashboard
    Then hợp đồng của A có nhãn "Sắp hết hạn"

  Scenario: Xuất PDF hợp đồng
    When nhân viên A mở hợp đồng của mình và bấm tải PDF
    Then file PDF hiện đúng tiếng Việt có dấu
```

#### US-15 – Onboarding và offboarding
*Là* HR, *tôi muốn* ghi nhận ngày vào làm và nghỉ việc, *để* tài khoản tự mở và khóa đúng ngày, còn dữ liệu cũ vẫn giữ.

```gherkin
Feature: Vào làm và nghỉ việc

  Scenario: Nghỉ việc ngày tương lai
    Given hôm nay là 29/11/2026
    When HR ghi nhận A nghỉ việc ngày 05/12/2026
    Then A vẫn đăng nhập được đến hết ngày 04/12/2026
    And từ ngày 05/12/2026 token của A bị từ chối

  Scenario: Nhân viên nghỉ việc vẫn được quyết toán
    Given A nghỉ việc ngày 15/11/2026
    When HR tính lương kỳ 11/2026
    Then A vẫn có dòng lương cho phần ngày đã làm
```

#### US-16 – Hồ sơ thuế, bảo hiểm và dữ liệu nhạy cảm
*Là* HR, *tôi muốn* lưu hồ sơ thuế, bảo hiểm và tài khoản ngân hàng an toàn, *để* tính lương đúng và bảo vệ dữ liệu cá nhân.

```gherkin
Feature: Hồ sơ thuế và bảo hiểm

  Scenario: Thiếu hồ sơ thuế
    Given nhân viên A chưa có hồ sơ thuế
    When HR tính lương kỳ
    Then dòng lương của A ở trạng thái NEEDS_REVIEW và nêu rõ thiếu hồ sơ thuế

  Scenario: Mã hóa CCCD và số tài khoản
    When HR lưu CCCD và số tài khoản của A
    Then trong CSDL hai trường này được mã hóa AES-256-GCM
    And Manager và Admin không xem được giá trị đầy đủ
```

#### US-17 – Dữ liệu mẫu
*Là* nhóm phát triển, *tôi muốn* có dữ liệu mẫu đủ tình huống, *để* demo và kiểm thử sát thực tế.

```gherkin
Feature: Dữ liệu demo

  Scenario: Đủ cơ cấu công ty
    When CSDL chạy xong các migration seed
    Then có 100 nhân viên thuộc 7 phòng ban
    And có 85 nhân viên chính thức, 8 bán thời gian, 5 thử việc, 2 thực tập

  Scenario: Đủ tình huống
    Then dữ liệu có nhân viên mới, hợp đồng sắp hết hạn, nhân viên đã nghỉ việc, người có người phụ thuộc, Sales có doanh thu, có OT và có đơn nghỉ chờ duyệt
    And có lịch sử lương 3 tháng trước để xem phiếu lương
```

### EP-04 – Chấm công tại quầy và bảng công

#### US-18 – QR cá nhân động
*Là* nhân viên, *tôi muốn* bấm Chấm công trên điện thoại để hiện mã QR của mình, *để* chấm công tại quầy mà không cần thẻ.

```gherkin
Feature: QR cá nhân động

  Scenario: Hiện QR có đếm ngược
    Given nhân viên A đã đăng nhập trên điện thoại
    When A bấm "Chấm công"
    Then điện thoại hiện mã QR cỡ lớn, họ tên và đồng hồ đếm ngược 15 giây
    And mã không chứa mã nhân viên hay họ tên đọc được

  Scenario: Tự làm mới mã
    Given mã QR của A sắp hết 15 giây
    When đồng hồ về 0
    Then điện thoại tự lấy mã mới và mã cũ mất hiệu lực

  Scenario: Tự báo kết quả
    Given A đang mở màn hình QR
    When máy quầy ghi nhận check-in của A
    Then điện thoại của A tự hiện "Check-in thành công" kèm giờ ghi nhận
```

#### US-19 – Máy chấm công tại quầy (KIOSK)
*Là* công ty, *tôi muốn* máy quầy quét QR rồi chụp ảnh minh chứng, *để* chống chấm công hộ.

```gherkin
Feature: Chấm công tại quầy

  Background:
    Given máy quầy đăng nhập bằng tài khoản KIOSK gắn với điểm "Quầy lễ tân"

  Scenario: Check-in thành công
    Given nhân viên A chưa có bản ghi công hôm nay
    When máy quầy quét QR còn hạn của A
    Then máy quầy hiện "Xin chào <họ tên A> – Check-in" và đếm ngược 3 giây
    When máy quầy chụp ảnh và gửi lên
    Then hệ thống ghi check-in với giờ server lúc quét và điểm "Quầy lễ tân"

  Scenario: Quét lại ngay sau check-in
    Given A vừa check-in cách đây 5 phút
    When máy quầy quét QR mới của A
    Then hệ thống trả 409 TOO_SOON_TO_CHECK_OUT và không tạo check-out

  Scenario Outline: QR không hợp lệ
    When máy quầy gửi mã QR <tình trạng>
    Then hệ thống trả 422 <mã lỗi>
    And máy quầy không chuyển sang chụp ảnh

    Examples:
      | tình trạng            | mã lỗi     |
      | đã quá 15 giây        | QR_EXPIRED |
      | đã dùng một lần       | QR_USED    |
      | không do server cấp   | QR_INVALID |

  Scenario: Thiếu ảnh minh chứng
    Given máy quầy đã quét QR hợp lệ của A
    When máy quầy gửi lên mà không có ảnh
    Then hệ thống trả 422 PHOTO_REQUIRED và không ghi công

  Scenario: KIOSK gọi API khác
    When tài khoản KIOSK gọi API xem hồ sơ nhân viên
    Then hệ thống trả 403

  Scenario: Nhân viên gọi API của máy quầy
    When nhân viên A gọi API /kiosk/scan
    Then hệ thống trả 403

  Scenario: Ảnh minh chứng chỉ lưu 3 tháng
    Given ảnh chấm công của A đã quá 3 tháng và công của A không ở trạng thái NEEDS_REVIEW
    When job nền hằng đêm chạy
    Then nội dung ảnh bị xóa nhưng bản ghi công của A vẫn còn
    And xem ảnh đó trả 410 PHOTO_PURGED
    And kết quả job được ghi vào nhật ký chạy job

  Scenario: Không xóa ảnh còn cần cho nghiệp vụ
    Given ảnh quá 3 tháng nhưng công đang NEEDS_REVIEW hoặc lượt đang nghi vấn chưa đóng trong đợt hậu kiểm
    When job nền chạy
    Then ảnh được giữ lại

  Scenario: HR hậu kiểm ngẫu nhiên
    Given HR tạo đợt hậu kiểm tuần trước với tỷ lệ 3%
    Then hệ thống chọn ngẫu nhiên các lượt chấm QR còn ảnh, không gồm lượt của HR và không trùng đợt trước
    When HR xem ảnh một lượt và đánh dấu "Nghi vấn" mà không ghi chú
    Then hệ thống trả 422 NOTE_REQUIRED
    When HR đánh dấu "Nghi vấn" kèm ghi chú
    Then kết quả lưu người kiểm, thời điểm, ghi chú và không sửa lại được
    And báo cáo hậu kiểm tăng số lượt nghi vấn

  Scenario: Chỉ HR hậu kiểm
    When Employee, Manager hoặc Admin gọi API hậu kiểm ảnh
    Then hệ thống trả 403
```

#### US-20 – Bảng công
*Là* nhân viên, Manager và HR, *tôi muốn* xem bảng công có giờ vào/ra, phút trễ/sớm và ảnh minh chứng theo quyền, *để* đối chiếu khi cần.

```gherkin
Feature: Bảng công

  Scenario: Trễ 10 phút
    Given lịch của A bắt đầu 08:30
    When A check-in lúc 08:40
    Then bảng công ghi trễ 10 phút
    And không phát sinh khoản phạt tiền

  Scenario: Thiếu check-out
    Given A check-in nhưng không check-out
    When hết ngày
    Then bản ghi ở trạng thái NEEDS_REVIEW, không tự tính 0 công

  Scenario: Phạm vi xem ảnh minh chứng
    Then nhân viên xem ảnh của mình, Manager xem ảnh của team, HR xem toàn công ty
    And Admin không xem được ảnh minh chứng
```

#### US-21 – Điều chỉnh công
*Là* nhân viên, *tôi muốn* gửi điều chỉnh công khi không chấm được tại quầy, *để* không bị mất công.

```gherkin
Feature: Điều chỉnh công

  Scenario: Quên điện thoại
    Given A quên điện thoại nên không chấm công được ngày 20/11
    When A gửi điều chỉnh công kèm lý do và giờ đề xuất
    And Manager trực tiếp của A duyệt
    Then bảng công ngày 20/11 của A được cập nhật
    And bản ghi gốc và lịch sử thay đổi vẫn được giữ

  Scenario: Tự duyệt điều chỉnh của mình
    When Manager duyệt điều chỉnh công do chính mình gửi
    Then hệ thống trả 403
```

#### US-22 – Lịch làm việc, ngày lễ, chốt công
*Là* HR, *tôi muốn* quản lý lịch làm việc, ngày lễ và chốt công trước khi tính lương, *để* dữ liệu đầu vào của kỳ lương cố định.

```gherkin
Feature: Lịch làm việc và chốt công

  Scenario: Ngày lễ không trừ lương
    Given 02/09/2026 là ngày lễ hưởng lương
    When tính H_std tháng 9/2026
    Then ngày 02/09 không tính vào giờ phải làm và không trừ lương

  Scenario: Chốt công
    When HR chốt công kỳ 10/2026
    Then hệ thống lưu người chốt, thời điểm chốt và phiên bản snapshot
    And bảng công kỳ 10/2026 chỉ còn đọc

  Scenario: Mở chốt sau khi đã duyệt
    Given kỳ 10/2026 đã APPROVED
    When HR mở chốt công
    Then hệ thống trả 409
```

### EP-05 – Nghỉ phép và quỹ phép

#### US-23 – Đơn nghỉ phép duyệt một cấp
*Là* nhân viên, *tôi muốn* gửi đơn nghỉ phép online và được người đúng tuyến duyệt, *để* không phải làm giấy.

```gherkin
Feature: Đơn nghỉ phép

  Scenario: Gửi và duyệt đơn
    Given nhân viên Content A còn 5 ngày phép năm
    When A gửi đơn nghỉ 2 ngày phép năm
    Then đơn ở trạng thái PENDING và Lead Content nhận được thông báo
    When Lead Content duyệt đơn
    Then đơn chuyển APPROVED, quỹ phép của A còn 3 ngày
    And approval log ghi người duyệt, thời gian, trạng thái trước và sau

  Scenario: Từ chối phải có lý do
    When người duyệt từ chối đơn mà không nhập lý do
    Then hệ thống không cho từ chối

  Scenario: Người duyệt chính vắng mặt
    Given Lead Content vắng mặt và Operations Manager là người dự phòng đã chỉ định trước
    When Operations Manager duyệt đơn của A
    Then đơn được duyệt và ghi căn cứ dùng người dự phòng

  Scenario: Hai đơn trùng ngày gửi cùng lúc
    Given A có hai đơn nháp cùng ngày 10/12
    When A gửi cả hai đơn đồng thời
    Then chỉ một đơn chuyển PENDING, đơn còn lại bị từ chối vì trùng ngày

  Scenario: Hủy đơn đã duyệt
    Given đơn 2 ngày của A đã APPROVED
    When yêu cầu hủy của A được duyệt
    Then quỹ phép của A được hoàn lại 2 ngày
```

#### US-24 – Quỹ phép năm tự cấp
*Là* nhân viên, *tôi muốn* quỹ phép năm được cấp tự động đúng thâm niên, *để* biết mình còn bao nhiêu ngày nghỉ.

```gherkin
Feature: Quỹ phép năm

  Scenario Outline: Số ngày phép theo thâm niên
    Given nhân viên làm việc đủ <số năm> năm, đủ 12 tháng trong năm
    When tác vụ hằng ngày cấp quỹ phép đầu năm
    Then quỹ phép năm là <số ngày> ngày

    Examples:
      | số năm | số ngày |
      | 1      | 12      |
      | 5      | 13      |
      | 10     | 14      |

  Scenario: Đơn chờ duyệt chưa trừ quỹ
    When A gửi đơn 1 ngày và đơn đang PENDING
    Then số dư quỹ phép của A chưa thay đổi

  Scenario: Nghỉ vượt số dư
    Given A còn 1 ngày phép
    When A gửi đơn nghỉ 3 ngày phép năm
    Then hệ thống báo "Không đủ số dư phép năm"
```

#### US-25 – HR quản lý quỹ phép toàn công ty
*Là* HR, *tôi muốn* xem và điều chỉnh quỹ phép của mọi nhân viên, *để* xử lý các trường hợp đặc biệt.

```gherkin
Feature: Quản lý quỹ phép

  Scenario: Điều chỉnh quỹ phép
    When HR cộng 1 ngày phép cho A kèm lý do
    Then số dư của A tăng 1 ngày và lịch sử điều chỉnh ghi người, lý do

  Scenario: Điều chỉnh cho nhân viên không tồn tại
    When HR điều chỉnh quỹ phép cho mã nhân viên không tồn tại
    Then hệ thống trả 404 "Không tìm thấy nhân viên"
```

### EP-06 – Tăng ca (OT)

#### US-26 – Lịch OT, đăng ký và duyệt
*Là* Manager, *tôi muốn* công bố lịch OT để nhân viên đăng ký, *để* chỉ OT có kế hoạch mới được tính lương.

```gherkin
Feature: Lịch và đăng ký OT

  Scenario: Đăng ký lịch đã công bố
    Given Manager đã công bố lịch OT 18:00–21:00 ngày 25/11 cho team Content
    When nhân viên Content A đăng ký
    Then đăng ký ở trạng thái chờ duyệt theo tuyến

  Scenario: OT trùng giờ
    Given A đã có đăng ký OT 18:00–21:00 ngày 25/11
    When A đăng ký thêm một lịch OT 19:00–22:00 cùng ngày
    Then hệ thống từ chối vì trùng giờ

  Scenario: Đăng ký lịch không dành cho mình
    When nhân viên Sales đăng ký lịch OT chỉ dành cho team Content
    Then hệ thống từ chối
```

#### US-27 – Giờ OT thực tế
*Là* Manager, *tôi muốn* xác nhận giờ OT thực tế, *để* chỉ trả tiền cho giờ đã làm thật.

```gherkin
Feature: Xác nhận giờ OT thực tế

  Scenario: Thực tế ít hơn giờ duyệt
    Given A được duyệt OT 3 giờ
    When Manager xác nhận thực tế 2 giờ
    Then kỳ lương chỉ tính 2 giờ OT

  Scenario: OT qua nửa đêm
    Given A làm OT từ 22:00 ngày 25/11 đến 01:00 ngày 26/11
    When Manager xác nhận giờ thực tế
    Then hệ thống tách thành 2 giờ ngày 25/11 và 1 giờ ngày 26/11
    And các giờ sau 22:00 được đánh dấu là giờ đêm
```

### EP-07 – Thu nhập khác và Sales

#### US-28 – Phụ cấp, thưởng, khấu trừ
*Là* HR, *tôi muốn* nhập phụ cấp, thưởng và khấu trừ có căn cứ, *để* bảng lương không cộng trừ tùy tiện.

```gherkin
Feature: Khoản thu nhập và khấu trừ

  Scenario: Phụ cấp phân bổ theo giờ
    Given A vào làm giữa tháng
    When tính phụ cấp ăn trưa 730.000 đồng
    Then phụ cấp = ROUND_VND(730.000 × H_eligible / H_std)

  Scenario: Khoản khấu trừ bị cấm
    When HR nhập khoản "phạt đi trễ" để trừ lương
    Then hệ thống từ chối vì không dùng phạt tiền làm hình thức kỷ luật

  Scenario: Khoản trùng nguồn
    Given một khoản thưởng đã nhập với mã nguồn X
    When HR nhập lại khoản cùng mã nguồn X
    Then hệ thống từ chối, khoản không bị tính hai lần
```

#### US-29 – Doanh thu, KPI và hoa hồng Sales
*Là* Sales Executive, *tôi muốn* hoa hồng và thưởng KPI tính từ doanh thu đã nghiệm thu và đã thu tiền, *để* thu nhập phản ánh đúng kết quả.

```gherkin
Feature: Hoa hồng Sales

  Scenario Outline: Hoa hồng và KPI theo doanh thu
    Given Sales A có doanh thu đủ điều kiện <doanh thu> triệu, chỉ tiêu 100 triệu
    When tính lương kỳ
    Then hoa hồng là <hoa hồng> triệu và thưởng KPI là <KPI> triệu

    Examples:
      | doanh thu | hoa hồng | KPI |
      | 80        | 1,6      | 0   |
      | 100       | 2        | 1,5 |
      | 150       | 3        | 1,5 |

  Scenario: Doanh thu chưa thu tiền
    Given hợp đồng đã nghiệm thu nhưng khách chưa thanh toán
    When tính lương kỳ
    Then khoản doanh thu đó không vào KPI và hoa hồng

  Scenario: Hai Sales cùng nhận một khoản thu
    Then sau xác nhận, mỗi khoản thu chỉ có một Sales owner
```

### EP-08 – Kỳ lương và tính lương

#### US-30 – Tạo kỳ lương và kiểm tra trước khi tính
*Là* HR có grant PREPARE, *tôi muốn* hệ thống kiểm tra đủ dữ liệu trước khi tính, *để* biết ai thiếu gì thay vì ra kết quả sai.

```gherkin
Feature: Kỳ lương và kiểm tra trước khi tính

  Scenario: Kỳ chồng nhau
    Given đã có kỳ lương tháng 10/2026
    When HR tạo thêm một kỳ tháng 10/2026
    Then hệ thống từ chối

  Scenario: Thiếu dữ liệu đầu vào
    Given nhân viên A chưa có lịch làm việc hiệu lực
    When HR bấm "Kiểm tra trước khi tính"
    Then hệ thống liệt kê "A – thiếu lịch làm việc"
    And không gán 0 hay dùng lương mẫu cho A
```

#### US-31 – Tính lương theo công
*Là* HR, *tôi muốn* lương tính theo giờ công thực tế trên lịch cá nhân, *để* kết quả chính xác với mọi loại nhân viên.

```gherkin
Feature: Lương theo công

  Scenario: Đủ công nhận đủ lương
    Given A lương 15.000.000 đồng, đi làm đủ giờ theo lịch tháng 10/2026
    When tính lương kỳ 10/2026
    Then lương theo công của A là 15.000.000 đồng

  Scenario: Vào làm giữa tháng
    Given A vào làm ngày 16/10/2026
    When tính lương kỳ 10/2026
    Then lương theo công = ROUND_VND(lương tháng × H_paid / H_std)
    And H_std vẫn là giờ chuẩn của cả tháng, không rút ngắn

  Scenario: Làm tròn
    Then mọi khoản tiền làm tròn HALF_UP đến đồng ở từng dòng cuối
    And Gross, Net, Payable bằng tổng các dòng đã làm tròn

  Scenario: So với tính tay
    Given bộ ví dụ chuẩn P01–P08 trong payroll_rules.md
    When chạy engine tính lương
    Then kết quả khớp từng đồng với kết quả tính tay
```

#### US-32 – Tiền OT và làm đêm
*Là* nhân viên, *tôi muốn* tiền OT tính đúng hệ số theo loại ngày và giờ đêm, *để* được trả đúng luật.

```gherkin
Feature: Tiền OT

  Scenario Outline: Hệ số OT ban ngày
    Given R_ot = 100.000 đồng/giờ và A làm 2 giờ OT vào <loại ngày>
    When tính lương kỳ
    Then tiền OT là <số tiền> đồng

    Examples:
      | loại ngày   | số tiền |
      | ngày thường | 300.000 |
      | nghỉ tuần   | 400.000 |
      | ngày lễ     | 600.000 |

  Scenario: Không cộng chồng hệ số
    Given ngày lễ trùng ngày nghỉ tuần
    Then chỉ áp hệ số ngày lễ, không cộng thêm hệ số nghỉ tuần
```

#### US-33 – Bảo hiểm và thuế TNCN
*Là* HR, *tôi muốn* bảo hiểm và thuế tính theo bộ tham số đúng thời điểm, *để* kết quả truy được về căn cứ.

```gherkin
Feature: Bảo hiểm và thuế

  Scenario: Trần bảo hiểm
    Given mức đóng bảo hiểm của A vượt 20 lần mức tham chiếu
    When tính BHXH
    Then BHXH = ROUND_VND(20 × mức tham chiếu × 8%)

  Scenario: Thuế lũy tiến có người phụ thuộc
    Given A cư trú, có 1 người phụ thuộc hợp lệ
    When tính thuế TNCN
    Then giảm trừ gia cảnh = 15.500.000 + 6.200.000
    And thuế tính theo biểu lũy tiến 5 bậc

  Scenario: Thiếu tham số hiệu lực
    Given không có bộ tham số thuế hiệu lực cho ngày chi trả
    When tính lương
    Then hệ thống báo lỗi cần rà soát, không tự lấy bộ tham số mới nhất

  Scenario: Hai bộ tham số chồng hiệu lực
    When HR thêm bộ tham số có khoảng hiệu lực chồng với bộ đang có
    Then hệ thống từ chối
```

#### US-34 – Duyệt, khóa kỳ, ghi nhận chi trả
*Là* Giám đốc và Finance Manager, *tôi muốn* duyệt và khóa kỳ lương theo đúng trình tự, *để* bảng lương không bị sửa sau khi chốt.

```gherkin
Feature: Vòng đời kỳ lương

  Scenario: Luồng chuẩn
    Given kỳ 10/2026 ở trạng thái CALCULATED do HR tính
    When Giám đốc duyệt kỳ
    Then kỳ chuyển APPROVED
    When Finance Manager khóa kỳ
    Then kỳ chuyển LOCKED và phiếu lương được phát hành
    When Finance ghi nhận đã trả kèm ngày và chứng từ
    Then kỳ có trạng thái chi trả PAID, dữ liệu lương không đổi

  Scenario: Tính lại kỳ đã duyệt
    Given kỳ 10/2026 đã APPROVED
    When HR bấm tính lại
    Then hệ thống trả 409

  Scenario: Sửa kỳ đã khóa
    Given kỳ 10/2026 đã LOCKED
    When có người sửa một dòng lương qua API hoặc SQL trực tiếp
    Then API trả 409 PERIOD_LOCKED và trigger CSDL chặn câu lệnh SQL

  Scenario: Mở lại kỳ trước khi duyệt
    Given kỳ 10/2026 ở CALCULATED
    When HR mở lại kỳ kèm lý do
    Then kỳ về DRAFT, kết quả tính cũ bị vô hiệu và có audit
```

#### US-35 – Xung đột lợi ích
*Là* chủ doanh nghiệp, *tôi muốn* Giám đốc không tự duyệt kỳ lương có lương của chính mình khi chưa có quyết định xử lý, *để* đảm bảo minh bạch.

```gherkin
Feature: Xung đột lợi ích khi duyệt lương Giám đốc

  Scenario: Chặn duyệt
    Given kỳ 10/2026 có dòng lương của Giám đốc và chưa có quyết định xử lý
    When Giám đốc duyệt kỳ
    Then hệ thống trả 409 CONFLICT_OF_INTEREST và kỳ giữ CALCULATED
    And trang chi tiết kỳ hiện banner cảnh báo

  Scenario: Ghi nhận quyết định
    When HR nhập số quyết định, người xác nhận, ngày xác nhận và nội dung xử lý
    Then quyết định được lưu kèm audit
    And Giám đốc duyệt được kỳ

  Scenario: Ngày xác nhận ở tương lai
    When HR nhập ngày xác nhận sau ngày hôm nay
    Then form báo lỗi và không lưu
```

#### US-36 – Adjustment sau khóa kỳ
*Là* HR, *tôi muốn* sửa sai sót của kỳ đã khóa bằng khoản điều chỉnh ở kỳ sau, *để* kỳ gốc giữ nguyên.

```gherkin
Feature: Điều chỉnh lương sau khóa kỳ

  Scenario: Điều chỉnh vào kỳ sau
    Given kỳ 10/2026 đã LOCKED và phát hiện thiếu 500.000 đồng thưởng của A
    When HR tạo adjustment loại GROSS cho A, kỳ gốc 10/2026
    Then adjustment chỉ áp vào kỳ mở sau kỳ 10/2026
    And kỳ 10/2026, phiếu lương và snapshot không đổi

  Scenario: Người tạo tự duyệt
    When người tạo adjustment tự duyệt adjustment đó
    Then hệ thống trả 403

  Scenario: Thiếu lý do
    When HR tạo adjustment không có lý do và chứng từ
    Then hệ thống từ chối
```

### EP-09 – Phiếu lương, ESS, thông báo, báo cáo

#### US-37 – Phiếu lương PDF
*Là* nhân viên, *tôi muốn* xem và tải phiếu lương PDF của mình, *để* biết chi tiết thu nhập và khấu trừ.

```gherkin
Feature: Phiếu lương

  Scenario: Chỉ phát hành sau khi khóa
    Given kỳ 11/2026 mới ở APPROVED
    When nhân viên mở trang phiếu lương
    Then chưa có phiếu lương kỳ 11/2026

  Scenario: Xem phiếu của mình
    Given kỳ 10/2026 đã LOCKED
    When A tải phiếu lương kỳ 10/2026
    Then PDF hiện đúng tiếng Việt, có Gross, từng khoản bảo hiểm, thuế, Net và Payable
    And số liệu khớp với dòng lương đã khóa

  Scenario: Xem phiếu người khác
    When A gọi API tải phiếu lương của B
    Then hệ thống trả 404
```

#### US-38 – Cổng tự phục vụ nhân viên
*Là* nhân viên, *tôi muốn* một nơi xem hồ sơ, hợp đồng, bảng công, số dư phép và phiếu lương của mình, *để* không phải hỏi HR.

```gherkin
Feature: ESS

  Scenario: Dashboard cá nhân
    When nhân viên A mở trang chủ
    Then chỉ thấy dữ liệu của A: công hôm nay, số dư phép, đơn đang chờ, phiếu lương mới nhất
    And không thấy chức năng mà A không dùng được
```

#### US-39 – Thông báo và email
*Là* người dùng, *tôi muốn* nhận thông báo khi đơn được duyệt, có phiếu lương mới hoặc hợp đồng sắp hết hạn, *để* không bỏ lỡ việc quan trọng.

```gherkin
Feature: Thông báo

  Scenario: Đơn được duyệt
    When đơn nghỉ của A được duyệt
    Then A nhận thông báo trong ứng dụng
    And một email được đưa vào hàng đợi email_log và gửi qua Mailpit

  Scenario: Tắt nhận email
    Given A đã tắt nhận email
    When có phiếu lương mới
    Then A chỉ nhận thông báo trong ứng dụng

  Scenario: Đơn không có người duyệt
    Given đơn của A không xác định được người duyệt
    Then HR nhận thông báo để xử lý, không chỉ ghi audit
```

#### US-40 – Dashboard, báo cáo, xuất file
*Là* HR và người có grant VIEW, *tôi muốn* xem báo cáo nhân sự, OT, quỹ lương và xuất Excel, *để* phục vụ quản lý và đối soát.

```gherkin
Feature: Báo cáo

  Scenario: Xuất bảng lương Excel
    Given người dùng có grant VIEW và kỳ 10/2026 đã tính
    When bấm "Xuất Excel"
    Then tải về file .xlsx có đủ các cột lương, tiếng Việt hiển thị đúng
    And tổng tiền trong file khớp tổng trên màn hình

  Scenario: Xuất CSV
    When bấm "Xuất CSV"
    Then file CSV có BOM để Excel mở không lỗi font

  Scenario: Không có quyền xem lương
    Given Manager không có grant VIEW
    When Manager mở báo cáo quỹ lương
    Then hệ thống trả 403

  Scenario: Lọc kỳ lương
    When HR lọc danh sách kỳ lương theo năm 2026 và trạng thái LOCKED
    Then chỉ hiện các kỳ khớp bộ lọc
```

#### US-41 – Giao diện
*Là* người dùng, *tôi muốn* giao diện thống nhất, dùng được trên điện thoại và chỉ hiện menu mình dùng được, *để* thao tác nhanh, không nhầm.

```gherkin
Feature: Giao diện

  Scenario: Menu theo quyền
    When nhân viên thường đăng nhập
    Then sidebar không có mục Bảng lương, Tài khoản, Nhật ký hệ thống

  Scenario: Truy cập trang không có quyền
    When nhân viên gõ trực tiếp đường dẫn /accounts
    Then hiện trang 403 thân thiện

  Scenario: Màn hình điện thoại
    Given màn hình rộng 375px
    When mở trang Chấm công
    Then không có thanh cuộn ngang và nút bấm đủ lớn

  Scenario: Hỏi xác nhận thao tác nguy hiểm
    When HR bấm "Khóa kỳ lương" hoặc "Chấm dứt hợp đồng"
    Then hệ thống hỏi xác nhận trước khi thực hiện
```

### EP-10 – Audit, xử lý lỗi, tác vụ nền

#### US-42 – Audit log
*Là* kiểm toán nội bộ, *tôi muốn* mọi thao tác nhạy cảm được ghi lại và không sửa được, *để* truy vết khi có sự cố.

```gherkin
Feature: Nhật ký hệ thống

  Scenario: Ghi log thao tác nhạy cảm
    When HR sửa lương của A
    Then audit log ghi người thực hiện, thời điểm, hành động, giá trị trước và sau

  Scenario: Không sửa được log
    When chạy UPDATE hoặc DELETE trực tiếp trên bảng audit_log
    Then trigger CSDL chặn câu lệnh (APPEND_ONLY)

  Scenario: Lọc theo người thực hiện
    When Admin lọc nhật ký với người thực hiện là "hr@" từ 01/11 đến 30/11
    Then chỉ hiện các bản ghi do tài khoản khớp email tạo trong khoảng ngày đó
```

#### US-43 – Mã lỗi và thông báo lỗi
*Là* lập trình viên frontend, *tôi muốn* backend trả lỗi theo một cấu trúc thống nhất, *để* hiển thị thông báo dễ hiểu cho người dùng.

```gherkin
Feature: Xử lý lỗi

  Scenario Outline: Mã lỗi thống nhất
    When xảy ra tình huống <tình huống>
    Then API trả mã <mã>

    Examples:
      | tình huống                           | mã  |
      | không có token                       | 401 |
      | thiếu quyền chức năng                | 403 |
      | bản ghi ngoài phạm vi                | 404 |
      | sửa kỳ lương đã khóa                 | 409 |
      | ngày kết thúc trước ngày bắt đầu     | 422 |

  Scenario: Không lộ thông tin
    When backend gặp lỗi không mong muốn
    Then response không chứa stack trace, mật khẩu hay token
```

#### US-44 – Tác vụ định kỳ
*Là* HR, *tôi muốn* hệ thống tự xử lý các việc theo ngày, *để* không phải nhớ làm thủ công.

```gherkin
Feature: Tác vụ hằng ngày

  Scenario: Chạy lặp không tạo trùng
    Given tác vụ hằng ngày đã chạy hôm nay
    When tác vụ chạy lại lần nữa trong cùng ngày
    Then không tạo thêm thông báo hay quỹ phép trùng

  Scenario: Đúng múi giờ
    Then ngày hiệu lực được tính theo múi giờ Asia/Ho_Chi_Minh
```

### EP-11 – Kiểm thử, CI và chất lượng

#### US-45 – Unit test
*Là* lập trình viên, *tôi muốn* có unit test cho các phần tính toán, *để* sửa code không làm sai công thức.

```gherkin
Feature: Unit test

  Scenario: Chạy unit test
    When chạy "mvn test" trong thư mục backend
    Then toàn bộ unit test đạt (57/57 ở lần chạy 29/11/2026)
    And có test cho engine lương, thuế, bảo hiểm, chấm công, OT, quỹ phép, định dạng dữ liệu, ghi file xlsx
```

#### US-46 – Kiểm thử hồi quy API và phân quyền
*Là* tester, *tôi muốn* có bộ test tự động gọi API bằng từng vai trò, *để* chứng minh phân quyền và nghiệp vụ đúng.

```gherkin
Feature: Kiểm thử hồi quy

  Scenario: Chạy toàn bộ bộ hồi quy
    Given hệ thống chạy trên CSDL vừa khôi phục từ bản sao lưu sạch
    When chạy "python test/regression/run_all.py"
    Then các nhóm t1 đến t8 đều đạt
    And có đủ ca PM-01 đến PM-23

  Scenario: Kiểm thử đồng thời
    When 20 luồng cùng duyệt một đơn hoặc cùng quét một QR
    Then chỉ một thao tác thành công, dữ liệu không bị ghi trùng
```

#### US-47 – Tái kiểm thử thủ công và sửa lỗi
*Là* nhóm phát triển, *tôi muốn* kiểm thử lại từng chức năng trên giao diện và sửa lỗi tìm được, *để* sản phẩm ổn định trước demo.

```gherkin
Feature: Kiểm thử thủ công và sửa lỗi

  Scenario: Ghi nhận và sửa lỗi
    Given tester tìm thấy lỗi trên giao diện
    When tester ghi mã lỗi, bước tái hiện, kết quả mong đợi
    Then người phụ trách module sửa và commit với mã lỗi trong tin nhắn commit
    And tester kiểm tra lại và đánh dấu đạt
```

#### US-48 – CI, Playwright, độ phủ
*Là* trưởng nhóm, *tôi muốn* mỗi lần push đều tự chạy test, *để* phát hiện lỗi sớm.

```gherkin
Feature: Tích hợp liên tục

  Scenario: Push lên dev
    When thành viên push code lên nhánh dev
    Then GitHub Actions chạy build backend, unit test, build frontend, Playwright và đo độ phủ
    And CI báo xanh khi độ phủ từ 60% trở lên và mọi test đều đạt
```

### EP-12 – Bàn giao và demo

#### US-49 – Hướng dẫn cài đặt
*Là* giảng viên hoặc người chấm, *tôi muốn* có hướng dẫn cài đặt rõ ràng, *để* tự chạy được sản phẩm.

```gherkin
Feature: Hướng dẫn cài đặt

  Scenario: Làm theo hướng dẫn trên máy mới
    Given máy mới chỉ có Docker Desktop và Git
    When làm lần lượt các bước trong HuongDanCaiDat.md
    Then đăng nhập được bằng tài khoản demo trong README
```

#### US-50 – Báo cáo và tài liệu quản lý dự án
*Là* nhóm, *tôi muốn* báo cáo cuối kỳ và tài liệu quản lý dự án khớp với sản phẩm thật, *để* nộp đúng yêu cầu môn học.

```gherkin
Feature: Báo cáo cuối kỳ

  Scenario: Báo cáo cập nhật
    When mở file báo cáo Word
    Then không còn ô chờ chèn ảnh
    And số liệu kiểm thử khớp báo cáo kiểm thử cuối cùng
    And có Product Backlog, 3 sprint, Kanban, Q&A log, PCL và AI Audit Log
```

#### US-51 – Demo và nộp bài
*Là* nhóm, *tôi muốn* chạy thử kịch bản demo và đưa code lên nhánh main, *để* buổi bảo vệ không gặp sự cố.

```gherkin
Feature: Demo cuối kỳ

  Scenario: Kịch bản xuyên suốt
    Given CSDL vừa được dựng lại sạch
    When nhóm chạy kịch bản: đăng nhập từng vai trò → chấm công tại quầy → gửi và duyệt nghỉ phép → OT → tính, duyệt, khóa lương → nhân viên xem phiếu lương
    Then mọi bước chạy được, Console trình duyệt không có lỗi đỏ

  Scenario: Nộp bài
    When nhánh dev được merge vào main
    Then CI trên main báo xanh trước hạn nộp 02/12/2026
```
