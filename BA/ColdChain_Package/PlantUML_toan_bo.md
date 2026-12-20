# Mã PlantUML Cold Chain

Mỗi khối có thể sao chép vào PlantUML.

## UC00_overview

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title Tổng quan ca sử dụng
left to right direction
actor "Khách" as A0
actor "Người dùng" as A1
actor "Nhân viên" as A2
actor "Quản trị viên" as A3
actor "Arduino / bridge" as A4
actor "Bộ mô phỏng" as A5
actor "Agri Audit" as A6
rectangle "Cold Chain" {
  usecase "UC01 Đăng nhập" as U1
  usecase "UC02 Đăng ký tài khoản" as U2
  usecase "UC03 Duyệt tài khoản" as U3
  usecase "UC04 Quản lý tài khoản" as U4
  usecase "UC05 Đổi mật khẩu" as U5
  usecase "UC06 Xem tổng quan" as U6
  usecase "UC07 Quản lý kho" as U7
  usecase "UC08 Quản lý xe" as U8
  usecase "UC09 Quản lý thiết bị" as U9
  usecase "UC10 Nhận số đo Arduino" as U10
  usecase "UC11 Mô phỏng số đo" as U11
  usecase "UC12 Tra cứu dữ liệu giám sát" as U12
  usecase "UC13 Xử lý cảnh báo" as U13
  usecase "UC14 Đồng bộ lô Agri" as U14
  usecase "UC15 Điều xe lấy hàng" as U15
  usecase "UC16 Bàn giao kiểm định" as U16
  usecase "UC17 Giao lô đã duyệt" as U17
  usecase "UC18 Hoàn lô bị từ chối" as U18
  usecase "UC19 Theo dõi lô hàng" as U19
  usecase "UC20 Lập báo cáo" as U20
  usecase "UC21 Đồng bộ qua webhook" as U21
}
A0 --> U1
A0 --> U2
A1 --> U1
A1 --> U5
A1 --> U19
A2 --> U1
A2 --> U5
A2 --> U6
A2 --> U7
A2 --> U8
A2 --> U9
A2 --> U12
A2 --> U13
A2 --> U15
A2 --> U16
A2 --> U17
A2 --> U18
A2 --> U19
A2 --> U20
A3 --> U1
A3 --> U3
A3 --> U4
A3 --> U5
A3 --> U6
A3 --> U7
A3 --> U8
A3 --> U9
A3 --> U12
A3 --> U13
A3 --> U15
A3 --> U16
A3 --> U17
A3 --> U18
A3 --> U19
A3 --> U20
A4 --> U10
A5 --> U11
A6 --> U14
A6 --> U21
@enduml
```

## UC01_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC01 - Đăng nhập
start
:Nhập định danh và mật khẩu;
if (Thông tin đăng nhập và trạng thái hợp lệ?) then (Có)
:Kiểm tra thông tin và trạng thái tài khoản;
:Cấp JWT và mở trang theo vai trò;
:Phiên đăng nhập có vai trò được xác minh;
else (Không)
:Sai mật khẩu hoặc tài khoản chưa hoạt động thì từ chối đăng nhập;
endif
stop
@enduml
```

## UC01_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC01 - Đăng nhập
participant "Mọi tài khoản" as Nguoi
participant "Giao diện" as UI
participant "Backend" as API
participant "PostgreSQL" as DB
alt Luồng thành công
Nguoi -> UI: Nhập định danh và mật khẩu
UI -> API: POST /api/auth/login
API -> DB: Đọc tài khoản và trạng thái
DB -> API: Kết quả
API -> UI: Dữ liệu phản hồi
UI -> Nguoi: Hiển thị kết quả
else Có lỗi hoặc điều kiện không hợp lệ
note over Nguoi: Sai mật khẩu hoặc tài khoản chưa hoạt động thì từ chối đăng nhập
end
@enduml
```

## UC02_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC02 - Đăng ký tài khoản
start
:Nhập hồ sơ và vai trò;
if (Hồ sơ hợp lệ và chưa trùng?) then (Có)
:Kiểm tra dữ liệu và trùng lặp;
:Băm mật khẩu và lưu PENDING;
:Yêu cầu chờ quản trị viên duyệt;
else (Không)
:Dữ liệu sai hoặc trùng thì yêu cầu sửa;
endif
stop
@enduml
```

## UC02_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC02 - Đăng ký tài khoản
participant "Khách" as Nguoi
participant "Giao diện" as UI
participant "Backend" as API
participant "PostgreSQL" as DB
alt Luồng thành công
Nguoi -> UI: Nhập hồ sơ và vai trò
UI -> API: POST /api/auth/register
API -> DB: Kiểm tra trùng và lưu tài khoản PENDING
DB -> API: Kết quả
API -> UI: Dữ liệu phản hồi
UI -> Nguoi: Hiển thị kết quả
else Có lỗi hoặc điều kiện không hợp lệ
note over Nguoi: Dữ liệu sai hoặc trùng thì yêu cầu sửa
end
@enduml
```

## UC03_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC03 - Duyệt tài khoản
start
:Mở danh sách tài khoản;
if (Yêu cầu còn chờ và vai trò hợp lệ?) then (Có)
:Chọn yêu cầu và quyết định;
:Lưu ACTIVE hoặc REJECTED;
:Trạng thái và người duyệt được lưu;
else (Không)
:Yêu cầu đã xử lý hoặc vai trò sai thì báo lỗi;
endif
stop
@enduml
```

## UC03_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC03 - Duyệt tài khoản
participant "Quản trị viên" as Nguoi
participant "Giao diện" as UI
participant "Backend" as API
participant "PostgreSQL" as DB
alt Luồng thành công
Nguoi -> UI: Mở danh sách tài khoản
UI -> API: PATCH /api/auth/users/:id/approval
API -> DB: Cập nhật trạng thái và người duyệt
DB -> API: Kết quả
API -> UI: Dữ liệu phản hồi
UI -> Nguoi: Hiển thị kết quả
else Có lỗi hoặc điều kiện không hợp lệ
note over Nguoi: Yêu cầu đã xử lý hoặc vai trò sai thì báo lỗi
end
@enduml
```

## UC04_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC04 - Quản lý tài khoản
start
:Tải danh sách;
if (Thao tác tài khoản được phép?) then (Có)
:Chọn tài khoản và thao tác;
:Kiểm tra quyền và lưu thay đổi;
:Danh sách phản ánh thay đổi hợp lệ;
else (Không)
:Không cho tự đổi vai trò, tự xóa hoặc xóa quản trị viên hoạt động cuối cùng;
endif
stop
@enduml
```

## UC04_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC04 - Quản lý tài khoản
participant "Quản trị viên" as Nguoi
participant "Giao diện" as UI
participant "Backend" as API
participant "PostgreSQL" as DB
alt Luồng thành công
Nguoi -> UI: Tải danh sách
UI -> API: GET /api/auth/users
API -> DB: Đọc hoặc cập nhật hoặc xóa tài khoản theo quyền
DB -> API: Kết quả
API -> UI: Dữ liệu phản hồi
Nguoi -> UI: Chọn thao tác và xác nhận
UI -> API: PATCH /api/auth/users/:id/role hoặc DELETE /api/auth/users/:id
API -> DB: Đọc hoặc cập nhật hoặc xóa tài khoản theo quyền
DB -> API: Kết quả cập nhật
API -> UI: Trạng thái mới hoặc lỗi
UI -> Nguoi: Hiển thị kết quả
else Có lỗi hoặc điều kiện không hợp lệ
note over Nguoi: Không cho tự đổi vai trò, tự xóa hoặc xóa quản trị viên hoạt động cuối cùng
end
@enduml
```

## UC05_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC05 - Đổi mật khẩu
start
:Nhập mật khẩu hiện tại và mật khẩu mới;
if (Mật khẩu hiện tại đúng?) then (Có)
:Xác minh mật khẩu hiện tại;
:Băm và lưu mật khẩu mới;
:Mật khẩu mới được lưu;
else (Không)
:Sai mật khẩu hiện tại hoặc dữ liệu không hợp lệ thì từ chối;
endif
stop
@enduml
```

## UC05_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC05 - Đổi mật khẩu
participant "Tài khoản đã đăng nhập" as Nguoi
participant "Giao diện" as UI
participant "Backend" as API
participant "PostgreSQL" as DB
alt Luồng thành công
Nguoi -> UI: Nhập mật khẩu hiện tại và mật khẩu mới
UI -> API: PUT /api/auth/change-password
API -> DB: Đọc hash và lưu hash mật khẩu mới
DB -> API: Kết quả
API -> UI: Dữ liệu phản hồi
UI -> Nguoi: Hiển thị kết quả
else Có lỗi hoặc điều kiện không hợp lệ
note over Nguoi: Sai mật khẩu hiện tại hoặc dữ liệu không hợp lệ thì từ chối
end
@enduml
```

## UC06_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC06 - Xem tổng quan
start
:Mở tổng quan;
if (Có quyền xem tổng quan?) then (Có)
:Đọc số liệu và dữ liệu gần đây;
:Hiển thị các chỉ số;
:Người vận hành xem được tổng quan;
else (Không)
:Lỗi kết nối thì hiển thị trạng thái tải thất bại;
endif
stop
@enduml
```

## UC06_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC06 - Xem tổng quan
participant "Nhân viên, quản trị viên" as Nguoi
participant "Giao diện" as UI
participant "Backend" as API
participant "PostgreSQL" as DB
alt Luồng thành công
Nguoi -> UI: Mở tổng quan
UI -> API: GET /api/data/summary
API -> DB: Tổng hợp số liệu vận hành
DB -> API: Kết quả
API -> UI: Dữ liệu phản hồi
UI -> Nguoi: Hiển thị kết quả
else Có lỗi hoặc điều kiện không hợp lệ
note over Nguoi: Lỗi kết nối thì hiển thị trạng thái tải thất bại
end
@enduml
```

## UC07_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC07 - Quản lý kho
start
:Tải danh sách kho;
if (Thông tin kho hợp lệ?) then (Có)
:Chọn thêm hoặc sửa và nhập thông tin;
:Kiểm tra quyền và lưu;
:Danh mục kho được cập nhật;
else (Không)
:Xóa chỉ dành cho ADMIN và có thể bị chặn bởi tham chiếu;
endif
stop
@enduml
```

## UC07_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC07 - Quản lý kho
participant "Nhân viên, quản trị viên" as Nguoi
participant "Giao diện" as UI
participant "Backend" as API
participant "PostgreSQL" as DB
alt Luồng thành công
Nguoi -> UI: Tải danh sách kho
UI -> API: GET /api/warehouses
API -> DB: Đọc hoặc ghi danh mục warehouse
DB -> API: Kết quả
API -> UI: Dữ liệu phản hồi
Nguoi -> UI: Chọn thao tác và xác nhận
UI -> API: POST /api/warehouses hoặc PUT /api/warehouses/:id
API -> DB: Đọc hoặc ghi danh mục warehouse
DB -> API: Kết quả cập nhật
API -> UI: Trạng thái mới hoặc lỗi
UI -> Nguoi: Hiển thị kết quả
else Có lỗi hoặc điều kiện không hợp lệ
note over Nguoi: Xóa chỉ dành cho ADMIN và có thể bị chặn bởi tham chiếu
end
@enduml
```

## UC08_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC08 - Quản lý xe
start
:Chọn xe hoặc thêm xe;
if (Biển số và kho hợp lệ?) then (Có)
:Nhập biển số và kho;
:Lưu và tải lại danh sách;
:Thông tin xe được lưu;
else (Không)
:Biển số trùng hoặc kho sai thì báo lỗi, xóa cần ADMIN;
endif
stop
@enduml
```

## UC08_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC08 - Quản lý xe
participant "Nhân viên, quản trị viên" as Nguoi
participant "Giao diện" as UI
participant "Backend" as API
participant "PostgreSQL" as DB
alt Luồng thành công
Nguoi -> UI: Chọn xe hoặc thêm xe
UI -> API: GET /api/vehicles
API -> DB: Kiểm tra kho và ghi delivery_vehicle
DB -> API: Kết quả
API -> UI: Dữ liệu phản hồi
Nguoi -> UI: Chọn thao tác và xác nhận
UI -> API: POST /api/vehicles hoặc PUT /api/vehicles/:id
API -> DB: Kiểm tra kho và ghi delivery_vehicle
DB -> API: Kết quả cập nhật
API -> UI: Trạng thái mới hoặc lỗi
UI -> Nguoi: Hiển thị kết quả
else Có lỗi hoặc điều kiện không hợp lệ
note over Nguoi: Biển số trùng hoặc kho sai thì báo lỗi; xóa cần ADMIN
end
@enduml
```

## UC09_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC09 - Quản lý thiết bị
start
:Nhập mã thiết bị;
if (Mã thiết bị và phân công hợp lệ?) then (Có)
:Chọn kho hoặc xe nếu cần;
:Lưu thông tin thiết bị;
:Thiết bị có cấu hình mới;
else (Không)
:Mã trùng hoặc tham chiếu sai thì từ chối, xóa cần ADMIN;
endif
stop
@enduml
```

## UC09_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC09 - Quản lý thiết bị
participant "Nhân viên, quản trị viên" as Nguoi
participant "Giao diện" as UI
participant "Backend" as API
participant "PostgreSQL" as DB
alt Luồng thành công
Nguoi -> UI: Nhập mã thiết bị
UI -> API: GET /api/devices
API -> DB: Kiểm tra gán và ghi device
DB -> API: Kết quả
API -> UI: Dữ liệu phản hồi
Nguoi -> UI: Chọn thao tác và xác nhận
UI -> API: POST /api/devices hoặc PUT /api/devices/:id
API -> DB: Kiểm tra gán và ghi device
DB -> API: Kết quả cập nhật
API -> UI: Trạng thái mới hoặc lỗi
UI -> Nguoi: Hiển thị kết quả
else Có lỗi hoặc điều kiện không hợp lệ
note over Nguoi: Mã trùng hoặc tham chiếu sai thì từ chối; xóa cần ADMIN
end
@enduml
```

## UC10_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC10 - Nhận số đo Arduino
start
:Gửi số đo qua API;
if (Token và số đo hợp lệ?) then (Có)
:Xác thực và kiểm tra giá trị;
:Lưu số đo và tạo cảnh báo nếu cần;
:Số đo được lưu, cảnh báo mở được tạo khi vượt ngưỡng;
else (Không)
:Dữ liệu sai hoặc thiết bị ngừng hoạt động thì từ chối;
endif
stop
@enduml
```

## UC10_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC10 - Nhận số đo Arduino
participant "Arduino hoặc bridge" as Nguon
participant "Backend" as API
participant "PostgreSQL" as DB
alt Luồng thành công
Nguon -> API: POST telemetry và thông tin xác thực
API -> API: Kiểm tra token và khoảng giá trị
API -> DB: Lưu số đo, kiểm tra cảnh báo đang mở
API -> DB: Tạo cảnh báo nếu vượt ngưỡng và chưa có
DB -> API: Kết quả giao dịch
API -> Nguon: 201 hoặc lỗi
else Có lỗi hoặc điều kiện không hợp lệ
note over Nguon: Dữ liệu sai hoặc thiết bị ngừng hoạt động thì từ chối
end
@enduml
```

## UC11_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC11 - Mô phỏng số đo
start
:Chọn thiết bị hoạt động không phải Arduino;
if (Bộ mô phỏng được bật?) then (Có)
:Sinh nhiệt độ độ ẩm pin và tốc độ;
:Ghi bộ đệm mô phỏng;
:Dữ liệu mô phỏng được lưu riêng;
else (Không)
:Khi chưa có bảng hoặc lỗi ghi, dịch vụ ghi log, chu kỳ không chồng nhau;
endif
stop
@enduml
```

## UC11_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC11 - Mô phỏng số đo
participant "Bộ mô phỏng" as Job
participant "PostgreSQL" as DB
alt Luồng thành công
Job -> DB: Đọc thiết bị hoạt động
DB -> Job: Danh sách thiết bị
Job -> DB: Ghi telemetry_simulation
DB -> Job: Kết quả ghi
else Có lỗi hoặc điều kiện không hợp lệ
note over Job: Khi chưa có bảng hoặc lỗi ghi, dịch vụ ghi log; chu kỳ không chồng nhau
end
@enduml
```

## UC12_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC12 - Tra cứu dữ liệu giám sát
start
:Chọn bộ lọc hoặc thiết bị;
if (Số đo và quyền hợp lệ?) then (Có)
:Tải số đo và hiển thị biểu đồ;
:Ghi số đo thủ công khi cần;
:Lịch sử và trạng thái hiển thị theo dữ liệu lưu;
else (Không)
:Số đo ngoài giới hạn đầu vào bị từ chối;
endif
stop
@enduml
```

## UC12_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC12 - Tra cứu dữ liệu giám sát
participant "Nhân viên, quản trị viên" as Nguoi
participant "Giao diện" as UI
participant "Backend" as API
participant "PostgreSQL" as DB
alt Luồng thành công
Nguoi -> UI: Chọn bộ lọc hoặc thiết bị
UI -> API: GET /api/data
API -> DB: Đọc hoặc ghi data và kiểm tra ngưỡng
DB -> API: Kết quả
API -> UI: Dữ liệu phản hồi
Nguoi -> UI: Chọn thao tác và xác nhận
UI -> API: POST /api/data khi ghi số đo
API -> DB: Đọc hoặc ghi data và kiểm tra ngưỡng
DB -> API: Kết quả cập nhật
API -> UI: Trạng thái mới hoặc lỗi
UI -> Nguoi: Hiển thị kết quả
else Có lỗi hoặc điều kiện không hợp lệ
note over Nguoi: Số đo ngoài giới hạn đầu vào bị từ chối
end
@enduml
```

## UC13_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC13 - Xử lý cảnh báo
start
:Mở hàng đợi cảnh báo;
if (Cảnh báo và quyền hợp lệ?) then (Có)
:Chọn cảnh báo và xác nhận hoặc xử lý;
:Lưu trạng thái và người xác nhận;
:Trạng thái ACKNOWLEDGED hoặc RESOLVED được lưu;
else (Không)
:Không tìm thấy cảnh báo hoặc mất quyền thì báo lỗi;
endif
stop
@enduml
```

## UC13_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC13 - Xử lý cảnh báo
participant "Nhân viên, quản trị viên" as Nguoi
participant "Giao diện" as UI
participant "Backend" as API
participant "PostgreSQL" as DB
alt Luồng thành công
Nguoi -> UI: Mở hàng đợi cảnh báo
UI -> API: GET /api/alerts
API -> DB: Đọc alert và cập nhật trạng thái
DB -> API: Kết quả
API -> UI: Dữ liệu phản hồi
Nguoi -> UI: Chọn thao tác và xác nhận
UI -> API: PATCH /api/alerts/:id/status
API -> DB: Đọc alert và cập nhật trạng thái
DB -> API: Kết quả cập nhật
API -> UI: Trạng thái mới hoặc lỗi
UI -> Nguoi: Hiển thị kết quả
else Có lỗi hoặc điều kiện không hợp lệ
note over Nguoi: Không tìm thấy cảnh báo hoặc mất quyền thì báo lỗi
end
@enduml
```

## UC14_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC14 - Đồng bộ lô Agri
start
:Đăng nhập hoặc dùng token còn hạn;
if (Lô từ Agri hợp lệ?) then (Có)
:Lấy danh sách lô và kiểm tra hợp lệ;
:Nhập lô mới hoặc cập nhật quyết định khi đã bàn giao;
:Lô được đồng bộ theo mã duy nhất;
else (Không)
:Lỗi API thì thử lại ở chu kỳ sau, lô không hợp lệ bị bỏ qua;
endif
stop
@enduml
```

## UC14_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC14 - Đồng bộ lô Agri
participant "Bộ đồng bộ" as Job
participant "Agri Audit" as Agri
participant "PostgreSQL" as DB
alt Luồng thành công
Job -> Agri: POST /auth/login-auditor
Agri -> Job: Access token
Job -> Agri: GET /batches
Agri -> Job: Danh sách lô
Job -> DB: Kiểm tra mã và trạng thái
Job -> DB: Nhập lô hoặc cập nhật quyết định
DB -> Job: Kết quả giao dịch
else Có lỗi hoặc điều kiện không hợp lệ
note over Job: Lỗi API thì thử lại ở chu kỳ sau, lô không hợp lệ bị bỏ qua
end
@enduml
```

## UC15_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC15 - Điều xe lấy hàng
start
:Chọn kho đang hoạt động;
if (Xe và kho hợp lệ?) then (Có)
:Chọn xe hoạt động thuộc kho và chưa được gán lô khác;
:Xác nhận điều xe;
:Lô ở PICKUP_ASSIGNED, xe IN_TRANSIT;
else (Không)
:Xe bận hoặc kho không hợp lệ thì từ chối;
endif
stop
@enduml
```

## UC15_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC15 - Điều xe lấy hàng
participant "Nhân viên, quản trị viên" as Nguoi
participant "Giao diện" as UI
participant "Backend" as API
participant "PostgreSQL" as DB
alt Luồng thành công
Nguoi -> UI: Mở lô cần lấy hàng
UI -> API: GET kho và xe
API -> DB: Đọc kho và xe
DB -> API: Danh mục
API -> UI: Danh sách
Nguoi -> UI: Chọn kho và xe, xác nhận
UI -> API: PATCH /api/agri-batches/:id/logistics-status: PICKUP_ASSIGNED
API -> DB: Khóa lô, kiểm tra xe và kho, ghi sự kiện
DB -> API: Kết quả giao dịch
API -> UI: Trạng thái mới
UI -> Nguoi: Hiển thị kết quả
else Có lỗi hoặc điều kiện không hợp lệ
note over Nguoi: Xe bận hoặc kho không hợp lệ thì từ chối
end
@enduml
```

## UC16_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC16 - Bàn giao kiểm định
start
:Xác nhận hàng về kho;
if (Trạng thái cho phép bàn giao?) then (Có)
:Chuyển sang PICKED_UP;
:Bàn giao sang AT_INSPECTION;
:Xe được cập nhật trạng thái ACTIVE khi xác nhận về kho;
else (Không)
:Trạng thái trước không phù hợp thì từ chối chuyển;
endif
stop
@enduml
```

## UC16_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC16 - Bàn giao kiểm định
participant "Nhân viên, quản trị viên" as Nguoi
participant "Giao diện" as UI
participant "Backend" as API
participant "PostgreSQL" as DB
alt Luồng thành công
Nguoi -> UI: Xác nhận hàng về kho
UI -> API: PATCH /api/agri-batches/:id/logistics-status: PICKED_UP
API -> DB: Kiểm tra trạng thái và ghi bàn giao
DB -> API: Kết quả
API -> UI: Dữ liệu phản hồi
Nguoi -> UI: Chọn thao tác và xác nhận
UI -> API: PATCH logistics-status: AT_INSPECTION
API -> DB: Kiểm tra trạng thái và ghi bàn giao
DB -> API: Kết quả cập nhật
API -> UI: Trạng thái mới hoặc lỗi
UI -> Nguoi: Hiển thị kết quả
else Có lỗi hoặc điều kiện không hợp lệ
note over Nguoi: Trạng thái trước không phù hợp thì từ chối chuyển
end
@enduml
```

## UC17_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC17 - Giao lô đã duyệt
start
:Kiểm tra quyết định APPROVED và địa chỉ;
if (Lô đã duyệt và có địa chỉ?) then (Có)
:Xuất phát sang OUT_FOR_DELIVERY;
:Xác nhận DELIVERED;
:Lô hoàn tất và xe trở về ACTIVE;
else (Không)
:Thiếu địa chỉ hoặc chưa được duyệt thì không xuất phát;
endif
stop
@enduml
```

## UC17_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC17 - Giao lô đã duyệt
participant "Nhân viên, quản trị viên" as Nguoi
participant "Giao diện" as UI
participant "Backend" as API
participant "PostgreSQL" as DB
alt Luồng thành công
Nguoi -> UI: Kiểm tra quyết định APPROVED và địa chỉ
UI -> API: PATCH /api/agri-batches/:id/logistics-status: OUT_FOR_DELIVERY
API -> DB: Kiểm tra APPROVED và địa chỉ, ghi trạng thái giao
DB -> API: Kết quả
API -> UI: Dữ liệu phản hồi
Nguoi -> UI: Chọn thao tác và xác nhận
UI -> API: PATCH logistics-status với DELIVERED
API -> DB: Kiểm tra APPROVED và địa chỉ, ghi trạng thái giao
DB -> API: Kết quả cập nhật
API -> UI: Trạng thái mới hoặc lỗi
UI -> Nguoi: Hiển thị kết quả
else Có lỗi hoặc điều kiện không hợp lệ
note over Nguoi: Thiếu địa chỉ hoặc chưa được duyệt thì không xuất phát
end
@enduml
```

## UC18_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC18 - Hoàn lô bị từ chối
start
:Kiểm tra lý do từ chối và điểm lấy;
if (Lô đã bị từ chối?) then (Có)
:Xuất phát sang OUT_FOR_RETURN;
:Xác nhận RETURNED;
:Lô được hoàn và xe trở về ACTIVE;
else (Không)
:Chưa bị từ chối thì không cho hoàn hàng;
endif
stop
@enduml
```

## UC18_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC18 - Hoàn lô bị từ chối
participant "Nhân viên, quản trị viên" as Nguoi
participant "Giao diện" as UI
participant "Backend" as API
participant "PostgreSQL" as DB
alt Luồng thành công
Nguoi -> UI: Kiểm tra lý do từ chối và điểm lấy
UI -> API: PATCH /api/agri-batches/:id/logistics-status: OUT_FOR_RETURN
API -> DB: Kiểm tra REJECTED và ghi trạng thái hoàn
DB -> API: Kết quả
API -> UI: Dữ liệu phản hồi
Nguoi -> UI: Chọn thao tác và xác nhận
UI -> API: PATCH logistics-status với RETURNED
API -> DB: Kiểm tra REJECTED và ghi trạng thái hoàn
DB -> API: Kết quả cập nhật
API -> UI: Trạng thái mới hoặc lỗi
UI -> Nguoi: Hiển thị kết quả
else Có lỗi hoặc điều kiện không hợp lệ
note over Nguoi: Chưa bị từ chối thì không cho hoàn hàng
end
@enduml
```

## UC19_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC19 - Theo dõi lô hàng
start
:Tải danh sách lô có xe được gán;
if (Phiên đăng nhập hợp lệ?) then (Có)
:Tìm theo mã lô sản phẩm biển số hoặc tuyến;
:Hiển thị trạng thái và điểm đầu cuối;
:Người dùng xem thông tin chỉ đọc;
else (Không)
:Không có kết quả thì hiển thị danh sách rỗng;
endif
stop
@enduml
```

## UC19_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC19 - Theo dõi lô hàng
participant "Người dùng, nhân viên, quản trị viên" as Nguoi
participant "Giao diện" as UI
participant "Backend" as API
participant "PostgreSQL" as DB
alt Luồng thành công
Nguoi -> UI: Tải danh sách lô có xe được gán
UI -> API: GET /api/tracking
API -> DB: Truy vấn lô có xe và tuyến
DB -> API: Kết quả
API -> UI: Dữ liệu phản hồi
UI -> Nguoi: Hiển thị kết quả
else Có lỗi hoặc điều kiện không hợp lệ
note over Nguoi: Không có kết quả thì hiển thị danh sách rỗng
end
@enduml
```

## UC20_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC20 - Lập báo cáo
start
:Chọn khoảng thời gian;
if (Có quyền và khoảng thời gian hợp lệ?) then (Có)
:Tải số liệu tổng hợp;
:Hiển thị và xuất CSV khi được phép;
:Báo cáo sử dụng dữ liệu trong phạm vi chọn;
else (Không)
:Không có dữ liệu thì báo rỗng, lỗi tải thì thử lại;
endif
stop
@enduml
```

## UC20_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC20 - Lập báo cáo
participant "Nhân viên, quản trị viên" as Nguoi
participant "Giao diện" as UI
participant "Backend" as API
participant "PostgreSQL" as DB
alt Luồng thành công
Nguoi -> UI: Chọn khoảng thời gian
UI -> API: GET /api/data/reports
API -> DB: Tổng hợp số liệu từ dữ liệu giám sát
DB -> API: Kết quả
API -> UI: Dữ liệu phản hồi
UI -> Nguoi: Hiển thị kết quả
else Có lỗi hoặc điều kiện không hợp lệ
note over Nguoi: Không có dữ liệu thì báo rỗng; lỗi tải thì thử lại
end
@enduml
```

## UC21_activity

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C
title UC21 - Đồng bộ qua webhook
start
:Xác thực secret và kiểm tra payload;
if (Secret và sự kiện hợp lệ?) then (Có)
:Kiểm tra event_id và trạng thái;
:Lưu sự kiện và cập nhật lô;
:Sự kiện hợp lệ được ghi nhận một lần;
else (Không)
:Secret sai, sự kiện xung đột hoặc sai trạng thái thì từ chối;
endif
stop
@enduml
```

## UC21_sequence

```plantuml
@startuml
skinparam backgroundColor white
skinparam defaultFontName Segoe UI
skinparam shadowing false
skinparam ArrowColor #205A9C

title UC21 - Đồng bộ qua webhook
participant "Agri Audit" as Nguon
participant "Backend" as API
participant "PostgreSQL" as DB
alt Luồng thành công
Nguon -> API: Gửi yêu cầu lấy hàng hoặc quyết định
API -> API: Xác thực secret và payload
API -> DB: Kiểm tra event_id và trạng thái
API -> DB: Ghi sự kiện và cập nhật lô
DB -> API: Kết quả giao dịch
API -> Nguon: Phản hồi hoặc lỗi
else Có lỗi hoặc điều kiện không hợp lệ
note over Nguon: Secret sai, sự kiện xung đột hoặc sai trạng thái thì từ chối
end
@enduml
```

