# Bộ biểu đồ kiến trúc Cold Chain

Bộ sơ đồ mô tả hệ thống Cold Chain theo mã nguồn và các tệp SQL trong dự án. Mỗi sơ đồ có ảnh PNG để đưa vào slide, SVG để phóng to và mã PlantUML để chỉnh sửa.

| Biểu đồ | Nội dung | Tệp trong diagrams/ và plantuml/ |
|---|---|---|
| Triển khai | Trình duyệt, Render, Neon, Agri Audit và cầu nối Arduino | 01_trien_khai |
| Thành phần | Frontend, API, middleware, controller, dịch vụ nền và PostgreSQL | 02_thanh_phan |
| Gói | Các thư mục và phụ thuộc chính trong mã nguồn | 03_goi |
| Lớp lĩnh vực | Các khái niệm nghiệp vụ và quan hệ | 04_lop_linh_vuc |
| Lớp chi tiết | Các bảng, trường và khóa liên kết | 05_lop_chi_tiet |

## Cách sử dụng

- Mở ảnh trong `diagrams/` để chèn vào slide. Sơ đồ lớp chi tiết có thêm hai phần 05a (vận hành) và 05b (lô hàng) để trình bày dễ đọc.
- Mở tệp `.puml` tương ứng trong `plantuml/` bằng công cụ hỗ trợ PlantUML để chỉnh sửa và xuất ảnh.
- `build_architecture.py` tạo lại ảnh minh họa PNG/SVG và nguồn PlantUML. Cần Python và Pillow. Ảnh minh họa được vẽ bằng mã Python nên bố cục có thể khác khi kết xuất bằng PlantUML.

## Phạm vi và cách đọc

Backend dùng JavaScript theo module và PostgreSQL. Sơ đồ lớp lĩnh vực biểu diễn mô hình khái niệm. Sơ đồ lớp chi tiết biểu diễn các bản ghi logic theo bảng và khóa trong SQL, không mô tả các lớp JavaScript đã khai báo. Các quan hệ thể hiện cấu trúc và nghiệp vụ chính. Một lô có thể chưa có bản ghi điều phối trong lúc nhập dữ liệu.

Nguồn đối chiếu gồm `Backend/app.js`, `Backend/routes/`, `Backend/controllers/`, `Backend/services/`, `Backend/db.js`, `Backend/schema.sql` và `Backend/migrations/`. Sơ đồ triển khai thể hiện cấu hình dự kiến với Render và Neon. Trạng thái dịch vụ thực tế phụ thuộc cấu hình môi trường.
