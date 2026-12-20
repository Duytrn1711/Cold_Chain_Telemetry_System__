# Bộ tài liệu BA Cold Chain

- BA_Cold_Chain.docx — Tóm tắt, phạm vi, vai trò, quy tắc, dữ liệu, đặc tả 21 ca sử dụng và tiêu chí nghiệm thu.
- Dan_slide.md — Dàn thuyết trình 12–15 phút và câu hỏi thường gặp.
- plantuml/UC00_overview.puml — Mã sơ đồ ca sử dụng tổng quan.
- plantuml/UCxx_activity.puml và UCxx_sequence.puml — Mã từng sơ đồ hoạt động và tuần tự.
- diagrams/ — Hình PNG tương ứng để đưa vào slide.

Mở file .puml bằng PlantUML hoặc tiện ích PlantUML trong trình soạn thảo. Hình PNG được dựng từ cùng danh mục và luồng bằng build.py để tiện trình bày. Bố cục hình PNG có thể khác khi kết xuất bằng PlantUML.

## Danh mục sơ đồ

| Mã | Ca sử dụng |
| --- | --- |
| UC01 | Đăng nhập |
| UC02 | Đăng ký tài khoản |
| UC03 | Duyệt tài khoản |
| UC04 | Quản lý tài khoản |
| UC05 | Đổi mật khẩu |
| UC06 | Xem tổng quan |
| UC07 | Quản lý kho |
| UC08 | Quản lý xe |
| UC09 | Quản lý thiết bị |
| UC10 | Nhận số đo Arduino |
| UC11 | Mô phỏng số đo |
| UC12 | Tra cứu dữ liệu giám sát |
| UC13 | Xử lý cảnh báo |
| UC14 | Đồng bộ lô Agri |
| UC15 | Điều xe lấy hàng |
| UC16 | Bàn giao kiểm định |
| UC17 | Giao lô đã duyệt |
| UC18 | Hoàn lô bị từ chối |
| UC19 | Theo dõi lô hàng |
| UC20 | Lập báo cáo |
| UC21 | Đồng bộ qua webhook |

Webhook là phương án tích hợp tùy chọn. Luồng polling hiện tại được mô tả tại UC14.
