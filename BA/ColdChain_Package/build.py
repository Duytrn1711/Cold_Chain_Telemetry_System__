from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import textwrap

ROOT = Path(__file__).resolve().parent
for folder in ("plantuml", "diagrams"):
    (ROOT / folder).mkdir(exist_ok=True)

# Name, actor, objective, precondition, endpoint, steps, alternate, result
CASES = [
("Đăng nhập", "Mọi tài khoản", "Xác thực và mở đúng giao diện theo vai trò", "Tài khoản đã được tạo và phê duyệt", "POST /api/auth/login", "Nhập định danh và mật khẩu|Kiểm tra thông tin và trạng thái tài khoản|Cấp JWT và mở trang theo vai trò", "Sai mật khẩu hoặc tài khoản chưa hoạt động thì từ chối đăng nhập", "Phiên đăng nhập có vai trò được xác minh"),
("Đăng ký tài khoản", "Khách", "Gửi yêu cầu cấp tài khoản nhân viên hoặc người dùng", "Chưa có username và email trùng", "POST /api/auth/register", "Nhập hồ sơ và vai trò|Kiểm tra dữ liệu và trùng lặp|Băm mật khẩu và lưu PENDING", "Dữ liệu sai hoặc trùng thì yêu cầu sửa", "Yêu cầu chờ quản trị viên duyệt"),
("Duyệt tài khoản", "Quản trị viên", "Phê duyệt hoặc từ chối yêu cầu", "Đăng nhập với quyền ADMIN", "PATCH /api/auth/users/:id/approval", "Mở danh sách tài khoản|Chọn yêu cầu và quyết định|Lưu ACTIVE hoặc REJECTED", "Yêu cầu đã xử lý hoặc vai trò sai thì báo lỗi", "Trạng thái và người duyệt được lưu"),
("Quản lý tài khoản", "Quản trị viên", "Xem, đổi vai trò hoặc xóa tài khoản", "Có quyền ADMIN", "GET /api/auth/users; PATCH /api/auth/users/:id/role; DELETE /api/auth/users/:id", "Tải danh sách|Chọn tài khoản và thao tác|Kiểm tra quyền và lưu thay đổi", "Không cho tự đổi vai trò, tự xóa hoặc xóa quản trị viên hoạt động cuối cùng", "Danh sách phản ánh thay đổi hợp lệ"),
("Đổi mật khẩu", "Tài khoản đã đăng nhập", "Cập nhật mật khẩu cá nhân", "JWT hợp lệ", "PUT /api/auth/change-password", "Nhập mật khẩu hiện tại và mật khẩu mới|Xác minh mật khẩu hiện tại|Băm và lưu mật khẩu mới", "Sai mật khẩu hiện tại hoặc dữ liệu không hợp lệ thì từ chối", "Mật khẩu mới được lưu"),
("Xem tổng quan", "Nhân viên, quản trị viên", "Theo dõi chỉ số kho, xe, thiết bị và cảnh báo", "Có quyền STAFF trở lên", "GET /api/data/summary; GET /api/alerts/summary", "Mở tổng quan|Đọc số liệu và dữ liệu gần đây|Hiển thị các chỉ số", "Lỗi kết nối thì hiển thị trạng thái tải thất bại", "Người vận hành xem được tổng quan"),
("Quản lý kho", "Nhân viên, quản trị viên", "Xem và cập nhật danh mục kho", "Có quyền STAFF trở lên", "GET, POST /api/warehouses; PUT, DELETE /api/warehouses/:id", "Tải danh sách kho|Chọn thêm hoặc sửa và nhập thông tin|Kiểm tra quyền và lưu", "Xóa chỉ dành cho ADMIN và có thể bị chặn bởi tham chiếu", "Danh mục kho được cập nhật"),
("Quản lý xe", "Nhân viên, quản trị viên", "Quản lý xe và kho trực thuộc", "Có quyền STAFF và kho hợp lệ", "GET, POST /api/vehicles; PUT, DELETE /api/vehicles/:id", "Chọn xe hoặc thêm xe|Nhập biển số và kho|Lưu và tải lại danh sách", "Biển số trùng hoặc kho sai thì báo lỗi; xóa cần ADMIN", "Thông tin xe được lưu"),
("Quản lý thiết bị", "Nhân viên, quản trị viên", "Đăng ký và gán cảm biến cho kho hoặc xe", "Có quyền STAFF", "GET, POST /api/devices; PUT, DELETE /api/devices/:id", "Nhập mã thiết bị|Chọn kho hoặc xe nếu cần|Lưu thông tin thiết bị", "Mã trùng hoặc tham chiếu sai thì từ chối; xóa cần ADMIN", "Thiết bị có cấu hình mới"),
("Nhận số đo Arduino", "Arduino hoặc bridge", "Lưu số đo từ thiết bị và phát hiện vượt ngưỡng", "Có thông tin xác thực tích hợp và thiết bị hợp lệ", "POST /api/integrations/arduino/telemetry", "Gửi số đo qua API|Xác thực và kiểm tra giá trị|Lưu số đo và tạo cảnh báo nếu cần", "Dữ liệu sai hoặc thiết bị ngừng hoạt động thì từ chối", "Số đo được lưu, cảnh báo mở được tạo khi vượt ngưỡng"),
("Mô phỏng số đo", "Bộ mô phỏng", "Tạo dữ liệu demo có nhãn mô phỏng", "Bật TELEMETRY_SIMULATOR_ENABLED", "Dịch vụ publishTick và bảng telemetry_simulation", "Chọn thiết bị hoạt động không phải Arduino|Sinh nhiệt độ độ ẩm pin và tốc độ|Ghi bộ đệm mô phỏng", "Khi chưa có bảng hoặc lỗi ghi, dịch vụ ghi log; chu kỳ không chồng nhau", "Dữ liệu mô phỏng được lưu riêng"),
("Tra cứu dữ liệu giám sát", "Nhân viên, quản trị viên", "Xem lịch sử, lọc và ghi số đo", "Có quyền STAFF", "GET, POST /api/data; GET /api/data/device/:deviceId", "Chọn bộ lọc hoặc thiết bị|Tải số đo và hiển thị biểu đồ|Ghi số đo thủ công khi cần", "Số đo ngoài giới hạn đầu vào bị từ chối", "Lịch sử và trạng thái hiển thị theo dữ liệu lưu"),
("Xử lý cảnh báo", "Nhân viên, quản trị viên", "Xác nhận hoặc xử lý cảnh báo nhiệt độ", "Có quyền STAFF và cảnh báo tồn tại", "GET /api/alerts; PATCH /api/alerts/:id/status; POST /api/alerts/acknowledge-all", "Mở hàng đợi cảnh báo|Chọn cảnh báo và xác nhận hoặc xử lý|Lưu trạng thái và người xác nhận", "Không tìm thấy cảnh báo hoặc mất quyền thì báo lỗi", "Trạng thái ACKNOWLEDGED hoặc RESOLVED được lưu"),
("Đồng bộ lô Agri", "Dịch vụ đồng bộ, Agri Audit", "Nhận lô mới và cập nhật quyết định kiểm định", "Đã cấu hình API và tài khoản Auditor", "POST Agri /auth/login-auditor; GET Agri /batches", "Đăng nhập hoặc dùng token còn hạn|Lấy danh sách lô và kiểm tra hợp lệ|Nhập lô mới hoặc cập nhật quyết định khi đã bàn giao", "Lỗi API thì thử lại ở chu kỳ sau, lô không hợp lệ bị bỏ qua", "Lô được đồng bộ theo mã duy nhất"),
("Điều xe lấy hàng", "Nhân viên, quản trị viên", "Gán xe và kho tiếp nhận cho lô", "Lô ở PICKUP_REQUESTED", "PATCH /api/agri-batches/:id/logistics-status", "Chọn kho đang hoạt động|Chọn xe hoạt động thuộc kho và chưa được gán lô khác|Xác nhận điều xe", "Xe bận hoặc kho không hợp lệ thì từ chối", "Lô ở PICKUP_ASSIGNED, xe IN_TRANSIT"),
("Bàn giao kiểm định", "Nhân viên, quản trị viên", "Ghi nhận hàng về kho và bàn giao kiểm định", "Lô ở PICKUP_ASSIGNED", "PATCH /api/agri-batches/:id/logistics-status", "Xác nhận hàng về kho|Chuyển sang PICKED_UP|Bàn giao sang AT_INSPECTION", "Trạng thái trước không phù hợp thì từ chối chuyển", "Xe được cập nhật trạng thái ACTIVE khi xác nhận về kho"),
("Giao lô đã duyệt", "Nhân viên, quản trị viên", "Điều xe giao và xác nhận đến điểm tiêu thụ", "Lô DELIVERY_READY và có địa chỉ tiêu thụ", "PATCH /api/agri-batches/:id/logistics-status", "Kiểm tra quyết định APPROVED và địa chỉ|Xuất phát sang OUT_FOR_DELIVERY|Xác nhận DELIVERED", "Thiếu địa chỉ hoặc chưa được duyệt thì không xuất phát", "Lô hoàn tất và xe trở về ACTIVE"),
("Hoàn lô bị từ chối", "Nhân viên, quản trị viên", "Trả hàng về nông dân", "Lô ở RETURN_READY và REJECTED", "PATCH /api/agri-batches/:id/logistics-status", "Kiểm tra lý do từ chối và điểm lấy|Xuất phát sang OUT_FOR_RETURN|Xác nhận RETURNED", "Chưa bị từ chối thì không cho hoàn hàng", "Lô được hoàn và xe trở về ACTIVE"),
("Theo dõi lô hàng", "Người dùng, nhân viên, quản trị viên", "Tra cứu lô, xe và điểm đầu cuối tuyến", "Đăng nhập hợp lệ", "GET /api/tracking", "Tải danh sách lô có xe được gán|Tìm theo mã lô sản phẩm biển số hoặc tuyến|Hiển thị trạng thái và điểm đầu cuối", "Không có kết quả thì hiển thị danh sách rỗng", "Người dùng xem thông tin chỉ đọc"),
("Lập báo cáo", "Nhân viên, quản trị viên", "Xem và xuất số liệu tuân thủ từ dữ liệu lưu", "Có quyền STAFF trở lên", "GET /api/data/reports", "Chọn khoảng thời gian|Tải số liệu tổng hợp|Hiển thị và xuất CSV khi được phép", "Không có dữ liệu thì báo rỗng; lỗi tải thì thử lại", "Báo cáo sử dụng dữ liệu trong phạm vi chọn"),
("Đồng bộ qua webhook", "Agri Audit", "Tiếp nhận yêu cầu lấy hàng hoặc quyết định từ hệ thống ngoài", "Đã cấu hình AGRI_WEBHOOK_SECRET và bên gửi sử dụng API", "POST /api/integrations/agri/batches/pickup-requests; POST /api/integrations/agri/batches/:batchCode/inspection-decision", "Xác thực secret và kiểm tra payload|Kiểm tra event_id và trạng thái|Lưu sự kiện và cập nhật lô", "Secret sai, sự kiện xung đột hoặc sai trạng thái thì từ chối", "Sự kiện hợp lệ được ghi nhận một lần"),
]

FONT = Path("C:/Windows/Fonts/segoeui.ttf")
BOLD = Path("C:/Windows/Fonts/seguisb.ttf")
def font(size, bold=False):
    return ImageFont.truetype(str(BOLD if bold else FONT), size)
INK, BLUE, PALE, LINE, GREEN = "#172b4d", "#205a9c", "#eaf2fb", "#9bb1c9", "#dff4e9"
def box(draw, xy, label, size=22, fill=PALE, bold=False):
    draw.rounded_rectangle(xy, radius=12, fill=fill, outline=LINE, width=2)
    x1,y1,x2,y2=xy
    draw.multiline_text(((x1+x2)/2,(y1+y2)/2), label, font=font(size,bold), fill=INK, anchor="mm", align="center", spacing=5)
def wrapped(s, width=55):
    return "\n".join(textwrap.wrap(s, width))
def arrow(draw, x1,y1,x2,y2):
    draw.line((x1,y1,x2,y2), fill=BLUE, width=3)
    if x1 == x2:
        draw.polygon([(x2,y2),(x2-7,y2-12),(x2+7,y2-12)],fill=BLUE)
    elif x2 > x1:
        draw.polygon([(x2,y2),(x2-12,y2-7),(x2-12,y2+7)],fill=BLUE)
    else:
        draw.polygon([(x2,y2),(x2+12,y2-7),(x2+12,y2+7)],fill=BLUE)
def save_puml(name, body):
    (ROOT/"plantuml"/(name+".puml")).write_text("@startuml\n"+body+"\n@enduml\n",encoding="utf-8")
STYLE = "skinparam backgroundColor white\nskinparam defaultFontName Segoe UI\nskinparam shadowing false\nskinparam ArrowColor #205A9C\n"
DB_ACTIONS = {
    1:"Đọc tài khoản và trạng thái", 2:"Kiểm tra trùng và lưu tài khoản PENDING",
    3:"Cập nhật trạng thái và người duyệt", 4:"Đọc hoặc cập nhật hoặc xóa tài khoản theo quyền",
    5:"Đọc hash và lưu hash mật khẩu mới", 6:"Tổng hợp số liệu vận hành",
    7:"Đọc hoặc ghi danh mục warehouse", 8:"Kiểm tra kho và ghi delivery_vehicle",
    9:"Kiểm tra gán và ghi device", 12:"Đọc hoặc ghi data và kiểm tra ngưỡng",
    13:"Đọc alert và cập nhật trạng thái", 15:"Khóa lô, kiểm tra xe và kho, ghi sự kiện",
    16:"Kiểm tra trạng thái và ghi bàn giao", 17:"Kiểm tra APPROVED và địa chỉ, ghi trạng thái giao",
    18:"Kiểm tra REJECTED và ghi trạng thái hoàn", 19:"Truy vấn lô có xe và tuyến",
    20:"Tổng hợp số liệu từ dữ liệu giám sát", 21:"Kiểm tra event_id và cập nhật lô trong giao dịch"
}
CONDITIONS = [
    "Thông tin đăng nhập và trạng thái hợp lệ", "Hồ sơ hợp lệ và chưa trùng",
    "Yêu cầu còn chờ và vai trò hợp lệ", "Thao tác tài khoản được phép",
    "Mật khẩu hiện tại đúng", "Có quyền xem tổng quan", "Thông tin kho hợp lệ",
    "Biển số và kho hợp lệ", "Mã thiết bị và phân công hợp lệ", "Token và số đo hợp lệ",
    "Bộ mô phỏng được bật", "Số đo và quyền hợp lệ", "Cảnh báo và quyền hợp lệ",
    "Lô từ Agri hợp lệ", "Xe và kho hợp lệ", "Trạng thái cho phép bàn giao",
    "Lô đã duyệt và có địa chỉ", "Lô đã bị từ chối", "Phiên đăng nhập hợp lệ",
    "Có quyền và khoảng thời gian hợp lệ", "Secret và sự kiện hợp lệ"
]
REQUESTS = {
    1:"POST /api/auth/login", 2:"POST /api/auth/register",
    3:"PATCH /api/auth/users/:id/approval", 4:"GET /api/auth/users",
    5:"PUT /api/auth/change-password", 6:"GET /api/data/summary",
    7:"GET /api/warehouses", 8:"GET /api/vehicles", 9:"GET /api/devices",
    12:"GET /api/data", 13:"GET /api/alerts", 15:"PATCH logistics-status: PICKUP_ASSIGNED",
    16:"PATCH logistics-status: PICKED_UP", 17:"PATCH logistics-status: OUT_FOR_DELIVERY",
    18:"PATCH logistics-status: OUT_FOR_RETURN", 19:"GET /api/tracking",
    20:"GET /api/data/reports"
}
WRITE_REQUESTS = {
    4:"PATCH /api/auth/users/:id/role hoặc DELETE /api/auth/users/:id",
    7:"POST /api/warehouses hoặc PUT /api/warehouses/:id",
    8:"POST /api/vehicles hoặc PUT /api/vehicles/:id",
    9:"POST /api/devices hoặc PUT /api/devices/:id",
    12:"POST /api/data khi ghi số đo",
    13:"PATCH /api/alerts/:id/status",
    16:"PATCH logistics-status: AT_INSPECTION",
    17:"PATCH logistics-status với DELIVERED",
    18:"PATCH logistics-status với RETURNED"
}
def activity(i, case):
    name, actor, goal, pre, endpoint, steps, alt, result = case
    actions=steps.split("|")
    body=STYLE+f"title UC{i:02d} - {name}\nstart\n:"+actions[0]+f";\nif ({CONDITIONS[i-1]}?) then (Có)\n"
    body+="\n".join(":"+s.replace(";",",")+";" for s in actions[1:])+f"\n:{result.replace(';',',')};\nelse (Không)\n:{alt.replace(';',',')};\nendif\nstop"
    stem=f"UC{i:02d}_activity"
    save_puml(stem,body)
    labels=[actions[0],CONDITIONS[i-1]+"?",*actions[1:],result]
    height=140+len(labels)*90
    im=Image.new("RGB",(1200,height),"white"); d=ImageDraw.Draw(im)
    d.text((32,20),f"UC{i:02d}  {name} — Hoạt động",font=font(28,True),fill=INK)
    x=430; y=75
    d.ellipse((x-9,y,x+9,y+18),fill=BLUE); y+=35
    for j,label in enumerate(labels):
        if j==1:
            d.polygon([(x,y),(x+200,y+35),(x,y+70),(x-200,y+35)],fill=PALE,outline=LINE)
            d.multiline_text((x,y+35),wrapped(label,24),font=font(17,True),fill=INK,anchor="mm",align="center")
            arrow(d,x+200,y+35,700,y+35)
            box(d,(705,y-12,1175,y+76),wrapped(alt,39),18,"#fff0dc")
            d.text((655,y+5),"Không",font=font(17),fill=BLUE)
        else:
            box(d,(145,y,715,y+64),wrapped(label,48),20,GREEN if j==len(labels)-1 else PALE)
        if j < len(labels)-1: arrow(d,x,y+70,x,y+88)
        y+=90
    d.ellipse((x-11,y-3,x+11,y+19),outline=BLUE,width=3)
    im.save(ROOT/"diagrams"/(stem+".png"))

def sequence(i, case):
    name, actor, goal, pre, endpoint, steps, alt, result=case
    # Separate service driven flows from interactive requests.
    service=i in (10,11,14,21)
    participants=([("Nguon",actor),("API","Backend"),("DB","PostgreSQL")] if service else
                  [("Nguoi",actor),("UI","Giao diện"),("API","Backend"),("DB","PostgreSQL")])
    if i==14:
        participants=[("Job","Bộ đồng bộ"),("Agri","Agri Audit"),("DB","PostgreSQL")]
        events=[("Job","Agri","POST /auth/login-auditor"),("Agri","Job","Access token"),
                ("Job","Agri","GET /batches"),("Agri","Job","Danh sách lô"),
                ("Job","DB","Kiểm tra mã và trạng thái"),("Job","DB","Nhập lô hoặc cập nhật quyết định"),
                ("DB","Job","Kết quả giao dịch")]
    elif i==11:
        participants=[("Job","Bộ mô phỏng"),("DB","PostgreSQL")]
        events=[("Job","DB","Đọc thiết bị hoạt động"),("DB","Job","Danh sách thiết bị"),
                ("Job","DB","Ghi telemetry_simulation"),("DB","Job","Kết quả ghi")]
    elif i==10:
        events=[("Nguon","API","POST telemetry và thông tin xác thực"),("API","API","Kiểm tra token và khoảng giá trị"),
                ("API","DB","Lưu số đo, kiểm tra cảnh báo đang mở"),("API","DB","Tạo cảnh báo nếu vượt ngưỡng và chưa có"),
                ("DB","API","Kết quả giao dịch"),("API","Nguon","201 hoặc lỗi")]
    elif i==21:
        events=[("Nguon","API","Gửi yêu cầu lấy hàng hoặc quyết định"),("API","API","Xác thực secret và payload"),
                ("API","DB","Kiểm tra event_id và trạng thái"),("API","DB","Ghi sự kiện và cập nhật lô"),
                ("DB","API","Kết quả giao dịch"),("API","Nguon","Phản hồi hoặc lỗi")]
    elif service:
        events=[("Nguon","API",endpoint),("API","DB","Kiểm tra và ghi dữ liệu"),
                ("DB","API","Kết quả"),("API","Nguon","Phản hồi")]
    else:
        events=[("Nguoi","UI",case[5].split("|")[0]),("UI","API",REQUESTS.get(i,endpoint)),
                ("API","DB",DB_ACTIONS.get(i,"Đọc hoặc cập nhật theo quyền")),("DB","API","Kết quả"),
                ("API","UI","Dữ liệu phản hồi")]
        if i==15:
            events=[("Nguoi","UI","Mở lô cần lấy hàng"),("UI","API","GET kho và xe"),
                    ("API","DB","Đọc kho và xe"),("DB","API","Danh mục"),("API","UI","Danh sách"),
                    ("Nguoi","UI","Chọn kho và xe, xác nhận"),("UI","API",REQUESTS[i]),
                    ("API","DB",DB_ACTIONS[i]),("DB","API","Kết quả giao dịch"),("API","UI","Trạng thái mới")]
        if i in (15,16,17,18):
            events=[(a,b,m.replace("PATCH logistics-status", "PATCH /api/agri-batches/:id/logistics-status")) for a,b,m in events]
        if i in WRITE_REQUESTS:
            events.extend([("Nguoi","UI","Chọn thao tác và xác nhận"),("UI","API",WRITE_REQUESTS[i]),
                           ("API","DB",DB_ACTIONS.get(i,"Lưu thay đổi")),("DB","API","Kết quả cập nhật"),
                           ("API","UI","Trạng thái mới hoặc lỗi")])
        events.append(("UI","Nguoi","Hiển thị kết quả"))
    lines=[STYLE,f"title UC{i:02d} - {name}"]
    for key,label in participants:
        lines.append(f'participant "{label}" as {key}')
    lines.append("alt Luồng thành công")
    for a,b,msg in events: lines.append(f"{a} -> {b}: {msg}")
    lines.extend(["else Có lỗi hoặc điều kiện không hợp lệ",
                  f"note over {participants[0][0]}: {alt}",
                  f"end"])
    stem=f"UC{i:02d}_sequence"; save_puml(stem,"\n".join(lines))
    width=1200; height=180+len(events)*75+100
    im=Image.new("RGB",(width,height),"white"); d=ImageDraw.Draw(im)
    d.text((25,18),f"UC{i:02d}  {name} — Tuần tự",font=font(28,True),fill=INK)
    xs={key: int(120 + j*(960/max(1,len(participants)-1))) for j,(key,_) in enumerate(participants)}
    for key,label in participants:
        x=xs[key]; box(d,(x-105,65,x+105,125),wrapped(label,20),18)
        for yy in range(125,height-85,14): d.line((x,yy,x,yy+7),fill=LINE,width=2)
    for j,(a,b,msg) in enumerate(events):
        y=180+j*75; x1,x2=xs[a],xs[b]
        if x1==x2:
            d.line([(x1,y),(x1+45,y),(x1+45,y+18),(x1,y+18)],fill=BLUE,width=3)
            d.polygon([(x1,y+18),(x1+12,y+11),(x1+12,y+25)],fill=BLUE)
        else: arrow(d,x1,y,x2,y)
        d.multiline_text(((x1+x2)/2,y-22),wrapped(msg,46),font=font(18),fill=INK,anchor="mm",align="center")
    box(d,(30,height-75,1170,height-12),wrapped("Nhánh lỗi: "+alt,100),17,"#fff0dc")
    im.save(ROOT/"diagrams"/(stem+".png"))

def overview():
    groups=[("Khách", [1,2]),("Người dùng", [1,5,19]),("Nhân viên", [1,5,6,7,8,9,12,13,15,16,17,18,19,20]),("Quản trị viên", [1,3,4,5,6,7,8,9,12,13,15,16,17,18,19,20]),("Arduino / bridge",[10]),("Bộ mô phỏng",[11]),("Agri Audit",[14,21])]
    lines=[STYLE,"title Tổng quan ca sử dụng","left to right direction"]
    for j,(label,_) in enumerate(groups): lines.append(f'actor "{label}" as A{j}')
    lines.append('rectangle "Cold Chain" {')
    for i,c in enumerate(CASES,1): lines.append(f'  usecase "UC{i:02d} {c[0]}" as U{i}')
    lines.append("}")
    for j,(_,ids) in enumerate(groups):
        for i in ids: lines.append(f"A{j} --> U{i}")
    save_puml("UC00_overview", "\n".join(lines))
    # Use case boundary and role associations keyed by case identifier.
    im=Image.new("RGB",(1200,1190),"white"); d=ImageDraw.Draw(im)
    d.text((25,18),"Tổng quan ca sử dụng Cold Chain",font=font(30,True),fill=INK)
    d.rounded_rectangle((20,65,1180,875),radius=18,outline=LINE,width=3)
    d.text((40,75),"Cold Chain",font=font(21,True),fill=BLUE)
    for idx,c in enumerate(CASES):
        col,row=idx%4,idx//4
        x,y=40+col*285,115+row*123
        d.ellipse((x,y,x+265,y+90),fill=PALE,outline=LINE,width=2)
        d.multiline_text((x+132,y+45),wrapped(f"UC{idx+1:02d} {c[0]}",23),font=font(18),fill=INK,anchor="mm",align="center")
    d.text((25,894),"Liên kết tác nhân theo mã ca sử dụng",font=font(21,True),fill=BLUE)
    for j,(label,ids) in enumerate(groups):
        d.text((30,928+j*32),label+"   —   "+", ".join(f"UC{i:02d}" for i in ids),font=font(17),fill=INK)
    im.save(ROOT/"diagrams"/"UC00_overview.png")

overview()
for i,c in enumerate(CASES,1):
    activity(i,c); sequence(i,c)

doc=Document()
sec=doc.sections[0]
sec.top_margin=sec.bottom_margin=Inches(0.85)
sec.left_margin=sec.right_margin=Inches(1)
normal=doc.styles["Normal"]
normal.font.name="Times New Roman"; normal.font.size=Pt(12)
normal.paragraph_format.space_after=Pt(6)
normal.paragraph_format.line_spacing=1.1
for name in ("Title","Heading 1","Heading 2","Heading 3"):
    st=doc.styles[name]; st.font.name="Times New Roman"; st.font.color.rgb=RGBColor.from_string("172B4D")
doc.styles["Title"].font.size=Pt(19)
doc.styles["Heading 1"].font.size=Pt(15)
doc.styles["Heading 2"].font.size=Pt(13)
footer=sec.footer.paragraphs[0]; footer.alignment=1
footer.add_run("Cold Chain | Tài liệu phân tích nghiệp vụ  •  ")
field=OxmlElement("w:fldSimple"); field.set(qn("w:instr"),"PAGE"); footer._p.append(field)
def h(t,n=1): doc.add_heading(t,n)
def p(t): doc.add_paragraph(t)
def table(headers,rows):
    t=doc.add_table(rows=1,cols=len(headers)); t.style="Light Shading Accent 1"
    for cell,txt in zip(t.rows[0].cells,headers): cell.text=txt
    for row in rows:
        for cell,txt in zip(t.add_row().cells,row): cell.text=str(txt)
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
def figure(file,caption,width=6.2):
    doc.add_picture(str(ROOT/"diagrams"/file),width=Inches(width))
    doc.add_paragraph(caption,style="Caption")
doc.add_heading("Phân tích nghiệp vụ Cold Chain Telemetry System",0)
p("Tài liệu BA phục vụ trình bày, rà soát nghiệp vụ và xây dựng kịch bản trình diễn. Phiên bản phản ánh mã nguồn trong workspace tại thời điểm biên soạn.")
h("1. Tóm tắt điều hành")
p("Cold Chain tiếp nhận lô nông sản từ Agri Audit, điều xe tới nông dân, nhận hàng tại kho và bàn giao kiểm định. Kết quả kiểm định quyết định lô được giao đến điểm tiêu thụ hay hoàn về nông dân. Hệ thống đồng thời quản lý kho, xe, thiết bị và dữ liệu nhiệt độ để nhân viên xử lý cảnh báo.")
p("Giá trị vận hành nằm ở việc theo dõi cùng một mã lô qua từng chặng, xác định xe phụ trách và ghi nhận quyết định. Dữ liệu mô phỏng phục vụ trình diễn được lưu riêng với số đo từ Arduino.")
h("2. Phạm vi và bên liên quan")
table(["Bên liên quan","Trách nhiệm"],[
("Khách","Đăng ký tài khoản và đăng nhập sau khi được duyệt."),
("Người dùng","Tra cứu lô có xe được gán, trạng thái và điểm đầu cuối tuyến."),
("Nhân viên","Quản lý kho, xe, thiết bị, số đo, cảnh báo và điều phối lô."),
("Quản trị viên","Có quyền nhân viên, duyệt và quản lý tài khoản, thực hiện thao tác xóa được bảo vệ."),
("Agri Audit","Cung cấp dữ liệu lô và kết quả kiểm định qua API."),
("Arduino và bridge","Gửi số đo thiết bị qua API tích hợp."),
("Bộ mô phỏng","Sinh số đo demo cho thiết bị được chọn khi bật cấu hình.")])
p("Phạm vi hiện tại gồm giao diện web, API Express, PostgreSQL và các dịch vụ nền. Tuyến hiển thị điểm đầu và điểm cuối từ dữ liệu hiện có. Mã nguồn được rà soát chưa chứng minh có GPS trực tiếp, điều hướng từng chặng hoặc bản đồ vị trí xe thời gian thực.")
h("3. Quy trình nghiệp vụ")
p("1. Agri Audit tạo lô. Cold Chain gọi API định kỳ, kiểm tra dữ liệu và tạo yêu cầu lấy hàng theo batch_code.")
p("2. Nhân viên chọn kho và xe hợp lệ. Lô chuyển từ PICKUP_REQUESTED sang PICKUP_ASSIGNED và xe sang IN_TRANSIT.")
p("3. Nhân viên xác nhận hàng về kho, lô chuyển PICKED_UP và xe về ACTIVE. Sau đó nhân viên bàn giao sang AT_INSPECTION.")
p("4. Dịch vụ đồng bộ nhận AUDITED hoặc REJECTED khi lô đã ở AT_INSPECTION. Lô chuyển DELIVERY_READY hoặc RETURN_READY.")
p("5. Nhân viên xuất phát giao hoặc hoàn hàng rồi xác nhận hoàn tất. Với giao hàng, hệ thống yêu cầu quyết định APPROVED và địa chỉ tiêu thụ.")
h("4. Quy tắc nghiệp vụ")
table(["Mã","Quy tắc"],[
("BR01","Mã lô Agri duy nhất. Webhook kiểm tra event_id để nhận diện sự kiện lặp."),
("BR02","Xe được chọn phải ACTIVE, thuộc kho được chọn và chưa gán cho lô đang hoạt động."),
("BR03","Quyết định kiểm định chỉ được áp dụng khi lô ở AT_INSPECTION và còn PENDING."),
("BR04","Lô được duyệt mới được giao. Lô bị từ chối mới được hoàn về nông dân."),
("BR05","Nhiệt độ dưới 2°C hoặc trên 8°C tạo cảnh báo ở luồng nhận số đo. Cảnh báo chưa xử lý cùng loại được kiểm tra trước khi tạo thêm."),
("BR06","Đăng ký tạo tài khoản PENDING. Quản trị viên duyệt với vai trò STAFF hoặc USER."),
("BR07","API xác minh JWT và đọc lại vai trò, trạng thái tài khoản trong cơ sở dữ liệu."),
("BR08","Không cho tự xóa hoặc đổi vai trò của mình. Bảo vệ quản trị viên hoạt động cuối cùng."),
("BR09","Dữ liệu mô phỏng tách ở telemetry_simulation. Thiết bị được coi trực tuyến khi có số đo gần đây theo logic truy vấn.")])
h("4.1. Trạng thái lô hàng",2)
table(["Trạng thái","Điều kiện chuyển tiếp"],[
("PICKUP_REQUESTED","Nhân viên chọn kho và xe để điều phối."),
("PICKUP_ASSIGNED","Xe đi lấy hàng. Xác nhận về kho để chuyển PICKED_UP."),
("PICKED_UP","Bàn giao kiểm định để chuyển AT_INSPECTION."),
("AT_INSPECTION","Chờ quyết định từ Agri. APPROVED chuyển DELIVERY_READY, REJECTED chuyển RETURN_READY."),
("DELIVERY_READY","Xuất phát khi đã duyệt và có địa chỉ tiêu thụ."),
("RETURN_READY","Xuất phát hoàn khi có quyết định từ chối."),
("OUT_FOR_DELIVERY / OUT_FOR_RETURN","Xác nhận hoàn tất để chuyển DELIVERED hoặc RETURNED."),
("DELIVERED / RETURNED / CANCELLED","Trạng thái kết thúc. Hủy được cho phép ở một số bước đầu.")])
h("5. Kiến trúc và dữ liệu")
p("Trình duyệt gọi API Express. Backend xác thực, kiểm tra quy tắc và truy vấn PostgreSQL. Bộ đồng bộ Agri gọi API ngoài theo chu kỳ 2–5 giây, mặc định 3 giây. Chu kỳ thực tế còn phụ thuộc thời gian đáp ứng và trạng thái dịch vụ ngoài.")
table(["Đối tượng","Dữ liệu và quan hệ"],[
("users","Tài khoản, vai trò, trạng thái và thông tin duyệt."),
("warehouse","Kho, tọa độ và trạng thái. Một kho có nhiều xe."),
("delivery_vehicle","Biển số duy nhất, kho trực thuộc và trạng thái."),
("device","Mã thiết bị, gán cho kho hoặc xe, trạng thái."),
("data","Số đo thiết bị thật hoặc ghi thủ công, nhiệt độ, độ ẩm, pin và tốc độ tùy chọn."),
("telemetry_simulation","Số đo mô phỏng theo thiết bị và slot, bộ đệm 60 vị trí."),
("alert","Cảnh báo gắn thiết bị, trạng thái và thời điểm xử lý."),
("agri_batches","Thông tin sản phẩm, nguồn gốc, số lượng và ngày sản xuất, hết hạn."),
("cold_chain_batch_operations","Một bản ghi vận hành cho mỗi lô, mã ngoài, xe, kho, quyết định và điểm tiêu thụ."),
("agri_batch_events","Lịch sử sự kiện tích hợp và chuyển trạng thái.")])
h("6. Sơ đồ ca sử dụng tổng quan")
figure("UC00_overview.png","Hình 1. Tổng quan ca sử dụng và liên kết tác nhân theo mã.")
p("Mã PlantUML tương ứng nằm trong plantuml/UC00_overview.puml. Các hình hoạt động và tuần tự của từng ca nằm trong diagrams. Mỗi hình có mã nguồn cùng mã UC trong plantuml.")
h("7. Đặc tả ca sử dụng")
for i,c in enumerate(CASES,1):
    name,actor,goal,pre,endpoint,steps,alt,result=c
    h(f"UC{i:02d} {name}",2)
    p(f"Tác nhân  {actor}. Mục tiêu  {goal}.")
    p(f"Điều kiện trước  {pre}.")
    p("Luồng chính")
    for step in steps.split("|"): doc.add_paragraph(step,style="List Number")
    p(f"Ngoại lệ  {alt}.")
    p(f"Kết quả  {result}.")
    p(f"Giao diện tích hợp  {endpoint}.")
    p(f"Sơ đồ  UC{i:02d}_activity và UC{i:02d}_sequence trong thư mục diagrams và plantuml.")
h("8. Minh họa luồng điều phối")
figure("UC15_activity.png","Hình 2. Hoạt động điều xe lấy hàng.")
figure("UC15_sequence.png","Hình 3. Tuần tự điều xe lấy hàng.")
h("9. Yêu cầu chất lượng và rủi ro")
p("Bảo mật yêu cầu JWT cho API vận hành, kiểm tra vai trò tại backend và giữ secret tích hợp ở môi trường máy chủ. Cần quản lý thời hạn token, mật khẩu và quyền truy cập cơ sở dữ liệu.")
p("Khả năng vận hành phụ thuộc kết nối PostgreSQL và API Agri. Polling có độ trễ và có thể bỏ qua lô thiếu trường bắt buộc. Theo dõi log đồng bộ và tình trạng số đo mới.")
p("Dữ liệu mô phỏng phục vụ demo và được đánh dấu riêng. Khi trình bày số đo thật, cần kiểm tra thiết bị đã gửi dữ liệu. Pin và tốc độ chỉ có khi nguồn gửi hoặc mô phỏng cung cấp.")
p("Các điểm cần xác nhận trước triển khai thực tế gồm cơ chế sinh ID, sao lưu, chính sách lưu dữ liệu, tải đồng thời và phân quyền chi tiết. Mã nguồn dùng MAX(id) + 1 ở một số luồng nên cần đánh giá tranh chấp khi tăng tải.")
p("Tài liệu chưa xác nhận SLA, tiêu chuẩn chứng nhận hoặc tích hợp bản đồ GPS. Các chỉ tiêu đó cần được chủ hệ thống thống nhất trước khi cam kết.")
h("9.1. Điều kiện dữ liệu và tích hợp",2)
p("Lô cần mã lô, tên sản phẩm, loại, nguồn gốc, số lượng dương và đơn vị. Ngày sản xuất, hạn sử dụng, ghi chú và thông tin người sản xuất có thể để trống theo luồng tiếp nhận. Điểm tiêu thụ phải có trước khi xuất phát giao.")
p("Số đo Arduino chấp nhận nhiệt độ từ −100 đến 100°C, độ ẩm và pin từ 0 đến 100%, tốc độ từ 0 đến 250 km/h khi có cung cấp. Cấu hình bridge có thể hiệu chỉnh nhiệt độ, vì vậy cần kiểm tra độ lệch với cảm biến trước khi sử dụng thực tế.")
p("Tích hợp pull dùng tài khoản Auditor để đọc danh sách lô. Tích hợp push yêu cầu secret riêng và event_id. Cả hai cần cấu hình phía máy chủ. Khi API ngoài lỗi, bộ đồng bộ thử lại ở chu kỳ sau.")
h("10. Tiêu chí nghiệm thu")
table(["Nhóm","Kết quả mong đợi"],[
("Tài khoản","Tài khoản PENDING không đăng nhập được. Admin duyệt thì tài khoản ACTIVE đăng nhập đúng vai trò."),
("Danh mục","Nhân viên thêm hoặc sửa kho, xe, thiết bị hợp lệ. API từ chối xóa khi thiếu quyền."),
("Giám sát","Số đo 5°C hiển thị an toàn. Số đo 9°C hoặc 1°C tạo cảnh báo nếu chưa có cảnh báo mở cùng loại."),
("Điều phối","Chọn xe thuộc kho hợp lệ, xác nhận về kho và bàn giao kiểm định theo thứ tự."),
("Giao và hoàn","Lô APPROVED có địa chỉ mới giao được. Lô REJECTED mới hoàn về nông dân."),
("Theo dõi","Tài khoản USER xem được danh sách lô đang theo dõi và tìm theo mã hoặc biển số."),
("Đồng bộ","Lô hợp lệ được nhập một lần. Quyết định chỉ áp dụng khi lô đã bàn giao kiểm định.")])
h("11. Nguồn đối chiếu")
p("README.md mô tả cài đặt và tích hợp. Backend/routes và Backend/controllers xác định API, quyền và chuyển trạng thái. Backend/services/agri-audit-poller.js và telemetry-simulator.js mô tả dịch vụ nền. Backend/schema.sql và Backend/migrations mô tả cấu trúc lưu trữ. Frontend/pages và Frontend/js mô tả các màn hình.")
p("Sơ đồ được xây dựng từ các luồng trong mã nguồn. Nhánh lỗi được tổng hợp theo nhóm để dễ trình bày. API webhook là lựa chọn tích hợp có sẵn và cần cấu hình phía gửi.")
doc.save(ROOT/"BA_Cold_Chain.docx")
with (ROOT/"PlantUML_toan_bo.md").open("w",encoding="utf-8") as out:
    out.write("# Mã PlantUML Cold Chain\n\nMỗi khối có thể sao chép vào PlantUML.\n\n")
    for source in sorted((ROOT/"plantuml").glob("*.puml")):
        out.write(f"## {source.stem}\n\n```plantuml\n{source.read_text(encoding='utf-8')}```\n\n")
