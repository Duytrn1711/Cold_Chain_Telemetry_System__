# Cold Chain Telemetry System

Hệ thống quản lý chuỗi lạnh dành cho doanh nghiệp vận tải nông sản. Cold Chain đồng bộ lô hàng từ Agri Audit, điều phối kho và xe, theo dõi nhiệt độ và độ ẩm, xử lý cảnh báo và tra cứu hành trình từ nông dân đến kho, điểm tiêu thụ hoặc chiều hoàn trả.

## Chức năng

- Quản lý kho, xe và thiết bị giám sát.
- Nhận số đo từ thiết bị qua HTTP hoặc cầu nối Arduino USB, lưu vào PostgreSQL và phát hiện nhiệt độ ngoài ngưỡng 2–8°C.
- Đồng bộ lô hàng và kết quả kiểm định từ Agri Audit bằng polling. Có API webhook tùy chọn.
- Điều phối lấy hàng, bàn giao kiểm định, giao hàng hoặc hoàn trả; xem lịch sử trạng thái, xe và kho.
- Quản lý yêu cầu đăng ký, vai trò và tài khoản. Người dùng có thể tra cứu lô và tuyến vận chuyển trong phạm vi được cấp quyền.
- Giao diện tiếng Việt và tiếng Anh, bảng điều khiển, biểu đồ, cảnh báo và báo cáo.
- Bộ mô phỏng telemetry tùy chọn phục vụ demo, lưu riêng với dữ liệu cảm biến.

## Kiến trúc

Frontend HTML/CSS/JavaScript được Express phục vụ cùng API REST. Backend Node.js dùng JWT và `pg` connection pool để kết nối PostgreSQL cục bộ hoặc Neon. Tác vụ đồng bộ Agri Audit và mô phỏng chạy trong tiến trình backend.

```text
Trình duyệt ── HTTP(S) ──> Express / Node.js ── PostgreSQL ──> Neon hoặc PostgreSQL local
                                 │
                                 ├── HTTPS polling ──> Agri Audit API
                                 └── nhận telemetry <── Arduino / USB bridge
```

## Cấu trúc dự án

| Thư mục | Nội dung |
|---|---|
| `Backend/app.js`, `db.js` | Khởi động Express, cấu hình kết nối PostgreSQL |
| `Backend/routes/`, `controllers/` | API, xác thực, phân quyền và nghiệp vụ |
| `Backend/services/` | Đồng bộ Agri Audit và mô phỏng telemetry |
| `Backend/schema.sql`, `migrations/` | Schema nền và các thay đổi SQL |
| `Backend/scripts/` | Tạo admin, kiểm tra Neon và cầu nối Arduino |
| `Frontend/` | Trang HTML, CSS và JavaScript |
| `BA/` | Tài liệu phân tích nghiệp vụ và biểu đồ PlantUML |
| `QA/` | Tài liệu và công cụ kiểm thử |

## Cài đặt local

### Yêu cầu

- Node.js 18 trở lên và npm.
- PostgreSQL hoặc một database Neon.
- PowerShell cho các ví dụ lệnh bên dưới. Cần `psql` nếu thiết lập SQL từ terminal.

### 1. Cài thư viện

Chạy từ thư mục gốc dự án.

```powershell
npm ci --prefix Backend
if (!(Test-Path .\Backend\.env)) { Copy-Item .\Backend\.env.example .\Backend\.env }
```

Nếu đã có `Backend/.env`, giữ nguyên tệp hiện có và chỉ bổ sung biến cần thiết. Backend đọc biến môi trường tiến trình, sau đó `.env.local` ở thư mục gốc và `Backend/.env`. Giá trị đã có được ưu tiên.

### 2. Cấu hình database

Với PostgreSQL local, tạo database rỗng rồi điền `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` trong `Backend/.env`. Nếu dùng Neon, đặt `DATABASE_URL` bằng chuỗi kết nối Neon có TLS trong `.env.local` hoặc biến môi trường. Khi có `DATABASE_URL`, ứng dụng ưu tiên chuỗi này.

Đặt `JWT_SECRET` ngẫu nhiên, riêng cho từng môi trường. Không commit tệp chứa mật khẩu, token hay chuỗi kết nối.

### 3. Khởi tạo schema cho database mới

Ví dụ với PostgreSQL local, thay tên database và tài khoản theo môi trường. Các lệnh SQL sau dành cho database rỗng.

```powershell
createdb -U postgres cold_chain_telemetry
psql -v ON_ERROR_STOP=1 -U postgres -d cold_chain_telemetry -f .\Backend\schema.sql
psql -v ON_ERROR_STOP=1 -U postgres -d cold_chain_telemetry -f .\Backend\migrations\20261113_agri_batches.sql
psql -v ON_ERROR_STOP=1 -U postgres -d cold_chain_telemetry -f .\Backend\migrations\20261113_user_registration.sql
psql -v ON_ERROR_STOP=1 -U postgres -d cold_chain_telemetry -f .\Backend\migrations\20261114_agri_batch_farmer_fields.sql
psql -v ON_ERROR_STOP=1 -U postgres -d cold_chain_telemetry -f .\Backend\migrations\20261115_agri_batch_field_constraints.sql
psql -v ON_ERROR_STOP=1 -U postgres -d cold_chain_telemetry -f .\Backend\migrations\20261115_split_agri_batch_logistics.sql
psql -v ON_ERROR_STOP=1 -U postgres -d cold_chain_telemetry -f .\Backend\migrations\20261123_telemetry_simulation.sql
psql -v ON_ERROR_STOP=1 -U postgres -d cold_chain_telemetry -f .\Backend\migrations\20261124_merge_manager_operator_roles_into_staff.sql
psql -v ON_ERROR_STOP=1 -U postgres -d cold_chain_telemetry -f .\Backend\migrations\20261124_vehicle_battery_speed.sql
```

Với Neon, có thể mở SQL Editor, chọn đúng database và chạy các tệp theo thứ tự trên. Sao lưu trước khi nâng cấp database đã có dữ liệu. Kiểm tra schema và các migration đã áp dụng trước khi chạy phần còn thiếu. Một số migration thêm constraint hoặc chuyển dữ liệu nên không chạy lặp tùy ý.

### 4. Tạo admin và chạy

Trong `Backend/.env`, đặt `BOOTSTRAP_ADMIN_USERNAME`, `BOOTSTRAP_ADMIN_PASSWORD` (ít nhất 12 ký tự) và `BOOTSTRAP_ADMIN_NAME`. Sau đó chạy

```powershell
npm run bootstrap-admin --prefix Backend
npm start --prefix Backend
```

Mở [http://localhost:3000](http://localhost:3000). Xóa thông tin bootstrap khỏi môi trường sau khi tạo admin. Người dùng mới gửi yêu cầu đăng ký và chờ admin phê duyệt.

Kiểm tra nhanh [http://localhost:3000/api/health](http://localhost:3000/api/health). Endpoint này kiểm tra tiến trình HTTP. Admin có thể gọi `GET /api/test-db` với JWT để kiểm tra PostgreSQL.

## Phân quyền

| Vai trò | Quyền chính |
|---|---|
| Admin | Quản lý tài khoản, phê duyệt và phân vai trò; quản lý vận hành, xóa các tài nguyên theo quyền |
| Staff | Quản lý kho, xe, thiết bị, telemetry, cảnh báo và điều phối lô hàng |
| User | Xem thông tin lô và tuyến vận chuyển qua trang theo dõi |

Backend chuẩn hóa vai trò Manager và Operator cũ thành Staff. Việc kiểm tra quyền được thực hiện tại API.

## Tích hợp Agri Audit

### Đồng bộ chủ động

Đặt các biến sau trong môi trường backend Cold Chain. Dùng tài khoản Auditor có quyền đọc danh sách lô trên Agri Audit.

```text
AGRI_AUDIT_API_URL=https://agri-audit-chain-backend.onrender.com
AGRI_AUDIT_AUDITOR_IDENTIFIER=<tài khoản Auditor>
AGRI_AUDIT_AUDITOR_PASSWORD=<mật khẩu Auditor>
AGRI_AUDIT_POLL_INTERVAL_MS=3000
```

Cold Chain gọi `POST /auth/login-auditor`, rồi đọc `GET /batches` bằng bearer token. Poller chạy ngay khi khởi động và kiểm tra định kỳ, với khoảng thời gian cấu hình giới hạn từ 2 đến 5 giây. Lỗi mạng, thời gian khởi động dịch vụ và chu kỳ xử lý có thể làm dữ liệu xuất hiện muộn hơn. Agri Audit không cần gọi webhook để dùng chế độ này.

Lô mới được nhập theo mã lô. Kết quả `AUDITED` hoặc `REJECTED` được đồng bộ khi lô đã được bàn giao kiểm định. Điểm tiêu thụ chỉ hiển thị nếu API Agri Audit trả dữ liệu tương ứng. Giá trị thiếu sẽ cần được cung cấp từ hệ thống nguồn.

### Luồng vận hành

1. Lô mới ở trạng thái chờ điều phối (`PICKUP_REQUESTED`).
2. Nhân viên chọn kho và xe, chuyển sang `PICKUP_ASSIGNED`.
3. Xác nhận hàng về kho (`PICKED_UP`), sau đó bàn giao kiểm định (`AT_INSPECTION`).
4. Khi được duyệt, lô chuyển sang `DELIVERY_READY`. Nhân viên xuất phát và xác nhận giao qua `OUT_FOR_DELIVERY` → `DELIVERED`.
5. Khi bị từ chối, lô chuyển sang `RETURN_READY`. Nhân viên xác nhận hoàn trả qua `OUT_FOR_RETURN` → `RETURNED`.

### API webhook tùy chọn

Khi hệ thống nguồn có thể gửi sự kiện, cấu hình `AGRI_WEBHOOK_SECRET` trên backend và gửi cùng giá trị qua header `x-agri-webhook-secret`.

- `POST /api/integrations/agri/batches/pickup-requests` — tạo yêu cầu lấy hàng.
- `POST /api/integrations/agri/batches/:batchCode/inspection-decision` — gửi quyết định kiểm định.

Sử dụng `event_id` duy nhất cho mỗi sự kiện. Quyết định duyệt cần địa chỉ tiêu thụ; quyết định từ chối cần lý do. Tránh bật hai luồng gửi cùng dữ liệu nếu chưa kiểm tra cơ chế chống trùng.

## API chính

Các API vận hành yêu cầu header `Authorization: Bearer <JWT>`. API đăng nhập và đăng ký dùng JSON.

| Phương thức và đường dẫn | Chức năng |
|---|---|
| `POST /api/auth/login`, `POST /api/auth/register` | Đăng nhập, gửi yêu cầu đăng ký |
| `GET /api/auth/registration-requests`, `PATCH /api/auth/users/:id/approval` | Admin duyệt đăng ký |
| `GET /api/auth/users`, `PATCH /api/auth/users/:id/role`, `DELETE /api/auth/users/:id` | Admin quản lý tài khoản |
| `/api/warehouses`, `/api/vehicles`, `/api/devices` | Danh mục kho, xe và thiết bị |
| `GET /api/data`, `GET /api/data/device/:deviceId` | Đọc telemetry |
| `GET /api/alerts`, `POST /api/alerts/acknowledge-all` | Xem và xác nhận cảnh báo |
| `GET /api/agri-batches`, `GET /api/agri-batches/:id` | Danh sách và chi tiết lô |
| `PATCH /api/agri-batches/:id/logistics-status` | Cập nhật bước vận hành |
| `GET /api/tracking` | Theo dõi lô và điểm đầu/cuối tuyến |
| `POST /api/integrations/arduino/telemetry` | Nhận số đo với token tích hợp |

Trang điều phối tại `/pages/agri-batches.html`, theo dõi tại `/pages/tracking.html`. Các trang kho, xe, thiết bị, cảnh báo và báo cáo nằm trong `Frontend/pages/`.

## Arduino và telemetry

Thiết lập `ARDUINO_INGEST_TOKEN` bằng secret ngẫu nhiên. Đặt `ARDUINO_DEVICE_TOKEN` nếu muốn dùng một mã thiết bị cố định. Có thể đặt một trong `ARDUINO_WAREHOUSE_ID` hoặc `ARDUINO_VEHICLE_ID` để gán thiết bị khi đăng ký tự động.

Gửi JSON đến `POST /api/integrations/arduino/telemetry` với header `x-arduino-token`. Ví dụ payload

```json
{
  "device_token": "ARDUINO-USB-01",
  "temperature": 5.6,
  "humidity": 65.2,
  "battery_percent": 90,
  "speed_kmh": 32
}
```

Nhiệt độ và mã thiết bị là thông tin cần có, mã có thể lấy từ cấu hình. Độ ẩm thiếu được lưu là 0; pin và tốc độ có thể bỏ trống. Các giá trị pin và tốc độ chỉ nên gửi khi thiết bị đo được.

Với Arduino USB, chạy cầu nối trên máy đang cắm board. Arduino xuất một object JSON trên mỗi dòng Serial. Đóng Serial Monitor để giải phóng cổng COM rồi chạy

```powershell
.\Backend\scripts\arduino-serial-bridge.ps1 -PortName COM5 -BaudRate 9600 -TemperatureOffset 0 -ApiUrl "https://your-service.onrender.com/api/integrations/arduino/telemetry"
```

Thay cổng, baud rate và host theo môi trường. Script hỏi token nếu chưa có trong biến môi trường. Mặc định script dùng offset −20°C; ví dụ trên đặt 0 để giữ nguyên số đo. Chỉ dùng offset khác 0 khi đã hiệu chuẩn cảm biến.

## Mô phỏng dữ liệu

Để demo, bật trên backend

```text
TELEMETRY_SIMULATOR_ENABLED=true
TELEMETRY_SIMULATOR_DEVICE_LIMIT=40
TELEMETRY_SIMULATOR_INTERVAL_MS=1000
```

Simulator chọn tối đa 40 thiết bị ACTIVE không phải Arduino và ghi vòng vào `telemetry_simulation`. Dữ liệu có nhãn mô phỏng và tách khỏi `data` của cảm biến. Tắt bằng `TELEMETRY_SIMULATOR_ENABLED=false`. Tần suất cao tạo tải cho database; cân nhắc tài nguyên Neon khi triển khai.

## Deploy trên Render

1. Tạo Web Service từ repository, chọn thư mục gốc repository để có cả `Backend` và `Frontend`.
2. Đặt Build Command là `npm ci --prefix Backend` và Start Command là `npm start --prefix Backend`.
3. Trong Environment, đặt `DATABASE_URL`, `JWT_SECRET` và các biến tích hợp cần dùng. Render cấp `PORT` cho dịch vụ.
4. Chuẩn bị schema trên database đích theo mục khởi tạo hoặc nâng cấp. Backend không tự chạy migration khi khởi động.
5. Deploy, mở URL dịch vụ và kiểm tra `/api/health`, đăng nhập, quyền truy cập và log đồng bộ. Nếu bật simulator, xác nhận giao diện phân biệt dữ liệu mô phỏng.

## Kiểm tra và tài liệu

- Kiểm tra kết nối Neon chỉ đọc từ thư mục gốc bằng `node Backend/scripts/check-neon-connection.js`.
- [Tài liệu QA](QA/Cold_Chain_QA_Test.docx) và các script trong `QA/`.
- [Bộ biểu đồ kiến trúc](BA/ColdChain_Package/architecture/README.md) gồm ảnh PNG, SVG và mã PlantUML.
- [Tài liệu BA](BA/BA_Cold_Chain_Telemetry_System.docx).

## Giấy phép

Dự án phục vụ học tập và phát triển nội bộ. Chưa khai báo giấy phép phát hành công khai.
