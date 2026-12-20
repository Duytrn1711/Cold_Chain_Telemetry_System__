# Dàn trình bày Cold Chain Telemetry System

Thời lượng gợi ý 12–15 phút. Mở sẵn tài khoản nhân viên và người dùng, một lô đã đồng bộ, một lô đã kiểm định và một thiết bị có số đo. Dùng dữ liệu demo có nhãn mô phỏng khi không có thiết bị thật.

## 1. Bối cảnh và vấn đề — 1 phút
- Chuỗi lạnh cần theo dõi nhiệt độ trong quá trình bảo quản và vận chuyển.
- Lô hàng đi qua nông dân, kho kiểm định và điểm tiêu thụ. Việc trao đổi thủ công dễ gây thiếu trạng thái hoặc nhầm xe.
- Lời nói gợi ý: “Website giúp đội vận hành biết lô nào đang ở chặng nào và thiết bị nào đang gửi số đo.”

## 2. Mục tiêu và phạm vi — 1 phút
- Quản lý kho, xe, thiết bị, số đo và cảnh báo.
- Tiếp nhận lô từ Agri Audit, điều phối và giao hoặc hoàn trả theo quyết định.
- Điểm tuyến hiển thị theo dữ liệu phân công. GPS trực tiếp cần nguồn vị trí riêng.

## 3. Vai trò — 1 phút
- Quản trị viên duyệt tài khoản, quản lý quyền và thực hiện thao tác xóa được phép.
- Nhân viên quản lý vận hành, cảnh báo và lô hàng.
- Người dùng tra cứu lô, xe và tuyến ở chế độ chỉ đọc.
- Hiển thị sơ đồ UC00 và giải thích tác nhân ngoài gồm Agri Audit và Arduino.

## 4. Kiến trúc — 1 phút
- Trình duyệt gọi API Express, API đọc và ghi PostgreSQL.
- Dịch vụ nền gọi Agri Audit định kỳ, Arduino gửi số đo qua API.
- Bộ mô phỏng có bảng riêng để phân biệt dữ liệu demo.

## 5. Đăng nhập và duyệt tài khoản — 1 phút
- Mở trang đăng nhập, giải thích trạng thái chờ duyệt.
- Quản trị viên chọn vai trò và duyệt yêu cầu.
- Dùng UC01–UC04 khi giải thích quyền.

## 6. Danh mục vận hành — 1 phút
- Mở kho, xe và thiết bị.
- Chỉ ra xe thuộc kho và thiết bị gắn với kho hoặc xe.
- Trạng thái trực tuyến phụ thuộc số đo gần đây.

## 7. Giám sát và cảnh báo — 1,5 phút
- Mở dữ liệu giám sát, chọn thiết bị và xem nhiệt độ theo thời gian.
- Giải thích ngưỡng 2–8°C và cảnh báo khi vượt ngưỡng.
- Mở cảnh báo, xác nhận rồi xử lý một cảnh báo demo.

## 8. Tiếp nhận lô Agri — 1 phút
- Mở Điều phối lô hàng Agri và chỉ ra mã lô, nguồn gốc, số lượng, điểm đến.
- Bộ đồng bộ lấy dữ liệu theo chu kỳ. Thời gian hiển thị phụ thuộc API ngoài.

## 9. Điều xe và bàn giao — 1,5 phút
- Chọn kho trước, sau đó chọn xe thuộc kho.
- Xác nhận điều xe, kiểm tra trạng thái đang đi lấy hàng.
- Xác nhận hàng về kho rồi bàn giao kiểm định. Dùng sơ đồ UC15 và UC16.

## 10. Giao hoặc hoàn hàng — 1,5 phút
- Lô được duyệt và có địa chỉ sẽ cho phép xuất phát giao.
- Lô bị từ chối được hoàn về nông dân.
- Xác nhận hoàn tất để cập nhật trạng thái lô và xe. Dùng UC17 và UC18.

## 11. Theo dõi và báo cáo — 1 phút
- Đăng nhập vai trò Người dùng, tìm lô bằng mã hoặc biển số.
- Quay về vai trò nhân viên để xem báo cáo theo thời gian và xuất dữ liệu.

## 12. Kết luận và hướng phát triển — 1 phút
- Hệ thống kết nối luồng lô hàng với quản lý thiết bị và xử lý cảnh báo.
- Hướng phát triển đề xuất gồm GPS trực tiếp, giám sát độ trễ đồng bộ và chính sách lưu trữ.
- Khi demo gặp lỗi kết nối, dùng ảnh hoặc dữ liệu demo đã chuẩn bị và nêu rõ nguồn.

## Câu hỏi thường gặp
- Dữ liệu có thật không? Số đo Arduino là dữ liệu nguồn gửi. Bộ mô phỏng lưu riêng và được gắn nhãn.
- Có xem được vị trí GPS trực tiếp không? Giao diện hiện thể hiện điểm đầu và cuối theo dữ liệu lô. Cần tích hợp GPS để theo dõi vị trí liên tục.
- Khi nào Agri cập nhật? Bộ đồng bộ mặc định chạy mỗi 3 giây, thời gian thực tế phụ thuộc phản hồi API và trạng thái lô.
- Người dùng có sửa lô không? Vai trò USER chỉ được tra cứu qua API theo dõi.
