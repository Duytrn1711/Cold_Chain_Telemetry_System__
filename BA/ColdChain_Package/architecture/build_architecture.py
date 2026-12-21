"""Draw the architecture views and export their editable PlantUML sources."""
from pathlib import Path
from xml.sax.saxutils import escape
from math import atan2, cos, sin, pi
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "diagrams"
SRC = ROOT / "plantuml"
OUT.mkdir(exist_ok=True)
SRC.mkdir(exist_ok=True)
S = 2
INK = "#20324B"
MUTED = "#53677D"
BLUE = "#215B98"
LINE = "#71869C"
TEAL = "#147D76"
FONT = Path("C:/Windows/Fonts/segoeui.ttf")
BOLD = Path("C:/Windows/Fonts/segoeuib.ttf")
if not FONT.exists():
    FONT = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    BOLD = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")

class Canvas:
    def __init__(self, width, height, title, subtitle):
        self.w, self.h = width, height
        self.im = Image.new("RGB", (width*S, height*S), "#F5F8FC")
        self.d = ImageDraw.Draw(self.im)
        self.svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">', '<rect width="100%" height="100%" fill="#F5F8FC"/>']
        self.text(35, 23, title, 29, INK, True)
        self.text(35, 64, subtitle, 16, MUTED)
    def rect(self, x,y,w,h, fill, stroke=LINE, radius=10):
        self.d.rounded_rectangle((x*S,y*S,(x+w)*S,(y+h)*S), radius*S, fill=fill, outline=stroke, width=2*S)
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
    def text(self,x,y,t,size=17,color=INK,bold=False):
        f=ImageFont.truetype(str(BOLD if bold else FONT),size*S)
        self.d.text((x*S,y*S),t,font=f,fill=color,anchor="lt")
        self.svg.append(f'<text x="{x}" y="{y+size}" font-family="Segoe UI,Arial,sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(t)}</text>')
    def line(self, pts, arrow=True, dashed=False, color=LINE):
        for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
            if dashed:
                length=((x2-x1)**2+(y2-y1)**2)**0.5
                if not length: continue
                for a in range(0,int(length),14):
                    b=min(a+8,length)
                    self.d.line(((x1+(x2-x1)*a/length)*S,(y1+(y2-y1)*a/length)*S,(x1+(x2-x1)*b/length)*S,(y1+(y2-y1)*b/length)*S),fill=color,width=2*S)
            else: self.d.line((x1*S,y1*S,x2*S,y2*S),fill=color,width=2*S)
        points=" ".join(f"{x},{y}" for x,y in pts)
        self.svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round"'+(' stroke-dasharray="8 6"' if dashed else '')+'/>')
        if arrow:
            (a,b),(x,y)=pts[-2:]
            angle=atan2(y-b,x-a)
            tri=[(x,y),(x-12*cos(angle-pi/6),y-12*sin(angle-pi/6)),(x-12*cos(angle+pi/6),y-12*sin(angle+pi/6))]
            self.d.polygon([(i*S,j*S) for i,j in tri],fill=color)
            self.svg.append('<polygon points="'+" ".join(f"{i:.1f},{j:.1f}" for i,j in tri)+f'" fill="{color}"/>')
    def label(self,x,y,t):
        f=ImageFont.truetype(str(FONT),14*S)
        w=f.getlength(t)/S+12
        self.rect(x-4,y-2,w,21,"#F5F8FC","#F5F8FC",3)
        self.text(x,y,t,14,MUTED)
    def card(self,x,y,w,title,lines=(),tag=None):
        h=46+len(lines)*25+(20 if tag else 0)
        self.rect(x,y,w,h,"#FFFFFF",BLUE)
        self.text(x+13,y+10,title,19,INK,True)
        if tag: self.text(x+13,y+35,tag,14,TEAL)
        top=y+39+(20 if tag else 0)
        for i,line in enumerate(lines): self.text(x+13,top+i*25,line,16,MUTED)
        return h
    def cls(self,x,y,w,name,fields,tag="bảng"):
        h=62+len(fields)*23
        self.rect(x,y,w,h,"#FFFFFF",BLUE)
        self.text(x+12,y+9,name,19,INK,True)
        self.text(x+12,y+34,tag,13,TEAL)
        self.line([(x,y+55),(x+w,y+55)],False,color="#B8C9DB")
        for i,f in enumerate(fields): self.text(x+12,y+61+i*23,f,15,MUTED)
        return h
    def save(self,name):
        self.im.save(OUT/(name+".png"),optimize=True)
        (OUT/(name+".svg")).write_text("\n".join(self.svg+["</svg>"]),encoding="utf-8")

def puml(name, body):
    header="@startuml\n!pragma layout smetana\nskinparam backgroundColor #F5F8FC\nskinparam defaultFontName Segoe UI\nskinparam shadowing false\nskinparam roundcorner 10\nskinparam classBackgroundColor white\nskinparam classBorderColor #215B98\nskinparam componentBackgroundColor white\n"
    (SRC/(name+".puml")).write_text(header+body.strip()+"\n@enduml\n",encoding="utf-8")

def deployment():
    c=Canvas(1440,870,"01  Biểu đồ triển khai","Các nút chạy và kết nối qua mạng của Cold Chain")
    c.rect(475,110,525,620,"#E8F1FB","#9FB8D1",16)
    c.text(495,126,"Render · Web Service",21,BLUE,True)
    c.card(35,160,350,"Trình duyệt",["Frontend HTML / CSS / JS","Admin, Staff, User"],"«device»")
    c.card(35,455,350,"Máy kết nối Arduino",["USB / Serial bridge","PowerShell hoặc bộ gửi HTTP"],"«device»")
    c.card(515,190,440,"Express / Node.js",["API REST và frontend tĩnh","JWT và kiểm tra vai trò"],"«executionEnvironment»")
    c.card(515,410,440,"Tác vụ trong tiến trình",["Agri Audit poller","Telemetry simulator (tùy cấu hình)"],"«service»")
    c.card(1050,155,350,"Neon PostgreSQL",["CSDL vận hành","Kết nối qua DATABASE_URL"],"«database»")
    c.card(1050,465,350,"Agri Audit API",["Đăng nhập auditor","Đọc danh sách và kết quả lô"],"«external service»")
    for pts in [[(385,218),(515,218)],[(385,515),(435,515),(435,285),(515,285)],[(955,225),(1025,225),(1025,216),(1050,216)],[(735,410),(735,330)],[(955,488),(1025,488),(1025,527),(1050,527)],[(955,300),(1015,300),(1015,265),(1050,265)]]:
        c.line(pts)
    c.label(390,192,"HTTPS")
    c.label(391,531,"HTTP(S)")
    c.label(968,189,"TLS")
    c.label(744,360,"gọi nội bộ")
    c.label(965,540,"HTTPS")
    c.text(35,786,"Ghi chú: Arduino nối USB với máy chạy bridge. Render nhận dữ liệu qua API; mô phỏng chạy trong backend.",16,MUTED)
    c.save("01_trien_khai")
    puml("01_trien_khai",'''
title Biểu đồ triển khai Cold Chain
node "Trình duyệt" as browser <<device>> { artifact "Frontend HTML / CSS / JS" as ui }
node "Máy kết nối Arduino" as edge <<device>> {
  artifact "Arduino" as arduino
  artifact "Serial bridge" as bridge
  arduino --> bridge : USB / Serial
}
node "Render Web Service" as render {
  node "Node.js" as nodejs <<executionEnvironment>> {
    artifact "Express API và static files" as api
    artifact "Agri Audit poller" as poller
    artifact "Telemetry simulator" as sim
  }
}
database "Neon PostgreSQL" as db
cloud "Agri Audit API" as agri
ui --> api : HTTPS / JSON
bridge --> api : HTTPS telemetry
api --> db : PostgreSQL / TLS
poller --> db : PostgreSQL / TLS
sim --> db : PostgreSQL / TLS
poller --> agri : HTTPS login + GET /batches
''')

def components():
    c=Canvas(1510,1000,"02  Biểu đồ thành phần","Phân tách giao diện, API, tác vụ nền và lưu trữ")
    c.rect(35,112,355,730,"#E8F1FB","#A8BDD1")
    c.text(51,130,"Frontend",22,BLUE,True)
    c.rect(440,112,640,730,"#E8F1FB","#A8BDD1")
    c.text(457,130,"Backend Express",22,BLUE,True)
    c.card(55,190,315,"Giao diện web",["Trang quản lý / theo dõi","i18n, biểu đồ, thông báo"])
    c.card(55,420,315,"API client",["api.js","JWT và HTTP requests"])
    c.card(460,190,285,"Routes",["auth, warehouse, vehicle","device, data, alert, agri"])
    c.card(775,190,285,"Auth middleware",["Xác minh JWT","Kiểm tra vai trò"])
    c.card(460,410,600,"Controllers",["Xử lý tài khoản, kho, xe, thiết bị","Telemetry, cảnh báo, lô và theo dõi"])
    c.card(460,650,285,"Dịch vụ nền",["Agri Audit poller","Telemetry simulator"])
    c.card(775,650,285,"Kết nối DB",["db.js / pg Pool","Truy vấn PostgreSQL"])
    c.card(1130,195,340,"Agri Audit API",["Login auditor","GET /batches"],"«external»")
    c.card(1130,445,340,"PostgreSQL",["Neon / local","Bảng và lịch sử"],"«database»")
    c.card(1130,690,340,"Arduino bridge",["POST telemetry","Token tích hợp"],"«external»")
    for pts in [[(210,320),(210,420)],[(370,470),(415,470),(415,240),(460,240)],[(745,240),(775,240)],[(600,295),(600,410)],[(920,295),(920,410)],[(920,550),(920,650)],[(745,704),(775,704)],[(1060,700),(1100,700),(1100,500),(1130,500)],[(600,650),(600,590),(1100,590),(1100,250),(1130,250)],[(1130,743),(1108,743),(1108,490),(1060,490)]]:
        c.line(pts)
    c.label(374,444,"HTTP")
    c.label(773,310,"quyền")
    c.label(1064,513,"SQL")
    c.text(35,901,"Controller và dịch vụ sử dụng pg Pool. Poller đọc API Agri Audit theo chu kỳ; simulator ghi dữ liệu có nhãn mô phỏng.",16,MUTED)
    c.save("02_thanh_phan")
    puml("02_thanh_phan",'''
title Biểu đồ thành phần Cold Chain
package "Frontend" {
  [Giao diện web] as ui
  [API client (api.js)] as client
}
package "Backend Express" {
  [Routes] as routes
  [Auth middleware] as auth
  [Controllers] as ctrl
  [Agri Audit poller] as poller
  [Telemetry simulator] as sim
  [db.js / pg Pool] as pool
}
cloud "Agri Audit API" as agri
database "PostgreSQL" as db
component "Arduino bridge" as bridge
ui --> client
client --> routes : HTTP / JWT
routes --> auth
routes --> ctrl
ctrl --> pool : SQL
poller --> pool
sim --> pool
pool --> db
poller --> agri : login / GET batches
bridge --> routes : POST telemetry
''')

def packages():
    c=Canvas(1440,920,"03  Biểu đồ gói","Ánh xạ các thư mục mã nguồn và phụ thuộc chính")
    c.rect(35,115,390,660,"#E8F1FB","#A8BDD1")
    c.text(53,130,"Frontend",22,BLUE,True)
    c.rect(495,115,600,660,"#E8F1FB","#A8BDD1")
    c.text(513,130,"Backend",22,BLUE,True)
    c.card(55,185,350,"pages / HTML",["login, dashboard, pages/*"])
    c.card(55,365,350,"js",["api.js, auth.js, i18n.js","Trang xe, kho, lô, cảnh báo"])
    c.card(55,555,350,"css / assets",["Kiểu hiển thị và tài nguyên"])
    c.card(520,185,265,"app.js",["Khởi động Express"])
    c.card(810,185,260,"routes",["*.routes.js"])
    c.card(520,365,265,"controllers",["*.controller.js","Auth, vận hành, lô"])
    c.card(810,365,260,"services",["agri-audit-poller.js","telemetry-simulator.js"])
    c.card(665,565,265,"db.js",["pg Pool / dotenv"])
    c.card(1150,365,255,"migrations",["SQL thay đổi schema"])
    c.card(1150,565,255,"schema.sql",["Schema nền"])
    for pts in [[(230,285),(230,365)],[(125,285),(125,555)],[(405,415),(460,415),(460,225),(520,225)],[(785,225),(810,225)],[(940,280),(940,315),(650,315),(650,365)],[(650,470),(650,535),(750,535),(750,565)],[(940,470),(940,535),(850,535),(850,565)],[(785,250),(800,250),(800,340),(940,340),(940,365)]]:
        c.line(pts)
    c.line([(1275,465),(1275,565)],dashed=True)
    c.label(430,390,"REST")
    c.text(35,825,"Mũi tên biểu thị phụ thuộc chính. migrations và schema.sql là tài nguyên SQL phục vụ thiết lập CSDL.",16,MUTED)
    c.save("03_goi")
    puml("03_goi",'''
title Biểu đồ gói Cold Chain
package "Frontend" {
  package "HTML / pages" as html
  package "js" as js
  package "css / assets" as css
}
package "Backend" {
  artifact "app.js" as app
  package "routes" as routes {}
  package "controllers" as controllers {}
  package "services" as services {}
  artifact "db.js" as db
  package "migrations" as migrations {}
  artifact "schema.sql" as schema
}
html ..> js
html ..> css
js ..> app : REST
app ..> routes
app ..> services
routes ..> controllers
controllers ..> db
services ..> db
migrations ..> schema : bổ sung schema
''')

def domain():
    c=Canvas(1510,1000,"04  Biểu đồ lớp lĩnh vực","Mô hình khái niệm của nghiệp vụ Cold Chain")
    nodes=[
        (45,130,"Tài khoản",["Vai trò","Trạng thái"]),
        (555,130,"Kho lạnh",["Tên, vị trí","Trạng thái"]),
        (1065,130,"Xe vận chuyển",["Biển số","Trạng thái"]),
        (555,380,"Thiết bị",["Mã thiết bị","Trạng thái kết nối"]),
        (45,630,"Số đo",["Nhiệt độ, độ ẩm","Pin, tốc độ, thời gian"]),
        (1065,630,"Cảnh báo",["Loại, nội dung","Trạng thái xử lý"]),
        (45,830,"Lô nông sản",["Sản phẩm, nguồn gốc","Số lượng, đơn vị"]),
        (555,760,"Điều phối lô",["Kho, xe, đích đến","Kết quả kiểm định"]),
        (1065,830,"Sự kiện lô",["Loại sự kiện","Thời điểm"]),
    ]
    for x,y,n,f in nodes: c.cls(x,y,395,n,f,"khái niệm")
    for pts in [
        [(950,205),(1065,205)],[(752,227),(752,380)],
        [(1260,227),(1260,310),(875,310),(875,380)],
        [(555,445),(485,445),(485,685),(440,685)],
        [(950,445),(1015,445),(1015,685),(1065,685)],
        [(440,880),(555,880)],[(950,880),(1065,880)],
        [(555,795),(510,795),(510,285),(650,285),(650,227)],
        [(950,785),(1000,785),(1000,345),(1320,345),(1320,227)],
    ]: c.line(pts,False)
    c.label(965,180,"1 : nhiều")
    c.label(759,285,"bố trí")
    c.label(1100,285,"gắn xe")
    c.label(455,525,"ghi nhận")
    c.label(965,525,"phát sinh")
    c.label(448,855,"1 : 1")
    c.label(955,855,"1 : nhiều")
    c.text(45,967,"Tài khoản thực hiện thao tác theo vai trò. Lô được đồng bộ từ Agri Audit; thông tin nông dân có thể đến từ hệ thống ngoài.",15,MUTED)
    c.save("04_lop_linh_vuc")
    puml("04_lop_linh_vuc",'''
title Biểu đồ lớp lĩnh vực Cold Chain
class "Tài khoản" as Account {
  Vai trò
  Trạng thái
}
class "Kho lạnh" as Warehouse {
  Tên, vị trí
  Trạng thái
}
class "Xe vận chuyển" as Vehicle {
  Biển số
  Trạng thái
}
class "Thiết bị" as Device {
  Mã thiết bị
  Trạng thái kết nối
}
class "Số đo" as Reading {
  Nhiệt độ, độ ẩm
  Pin, tốc độ, thời gian
}
class "Cảnh báo" as Alert {
  Loại, nội dung
  Trạng thái xử lý
}
class "Lô nông sản" as Batch {
  Sản phẩm, nguồn gốc
  Số lượng, đơn vị
}
class "Điều phối lô" as Operation {
  Kho, xe, đích đến
  Kết quả kiểm định
}
class "Sự kiện lô" as Event {
  Loại sự kiện
  Thời điểm
}
Warehouse "1" -- "0..*" Vehicle : quản lý
Warehouse "0..1" -- "0..*" Device : bố trí
Vehicle "0..1" -- "0..*" Device : gắn
Device "1" -- "0..*" Reading : ghi nhận
Device "1" -- "0..*" Alert : phát sinh
Batch "1" -- "1" Operation
Operation "1" -- "0..*" Event
Warehouse "0..1" -- "0..*" Operation : nhận hàng
Vehicle "0..1" -- "0..*" Operation : vận chuyển
Account ..> Alert : xử lý theo quyền
Account ..> Operation : điều phối theo quyền
note bottom of Batch
  Nguồn lô là Agri Audit.
  farmer_id tham chiếu hệ thống ngoài.
end note
''')

# Database record descriptions, not JavaScript class declarations.
CORE = {
    "User":("users",["id: bigint PK","username, email","password: hash","full_name, role, status","reviewed_by: bigint?","created_at, reviewed_at"]),
    "Warehouse":("warehouse",["id: bigint PK","warehouse_name: varchar","latitude, longitude: numeric?","status: varchar","created_at: timestamp"]),
    "Vehicle":("delivery_vehicle",["id: bigint PK","license_plate: varchar","warehouse_id: bigint FK","status: varchar","created_at: timestamp"]),
    "Device":("device",["id: bigint PK","device_token: varchar","warehouse_id: bigint? FK","vehicle_id: bigint? FK","status, created_at"]),
    "Reading":("data",["id: bigint PK","device_id: bigint FK","temperature, humidity","battery_percent, speed_kmh","created_at: timestamp"]),
    "Simulation":("telemetry_simulation",["device_id: bigint PK, FK","slot: smallint PK","temperature, humidity","battery_percent, speed_kmh","created_at: timestamptz"]),
    "Alert":("alert",["id: bigint PK","device_id: bigint FK","alert_type, alert_content","status, acknowledged_by?","acknowledged_at, resolved_at","created_at: timestamp"])
}
LOG = {
    "Batch":("agri_batches",["id: bigint PK","product_name, product_type","origin: varchar","note: text?","farmer_id: integer?","producer_name: varchar?","quantity: numeric, unit","production_date, expiry_date"]),
    "Operation":("cold_chain_batch_operations",["batch_id: bigint PK, FK","external_batch_code: unique","producer_phone, producer_email","pickup_latitude, pickup_longitude","consumption_point_name","consumption_address","consumption_latitude, consumption_longitude","inspection_decision, decision_reason","logistics_status","warehouse_id: bigint? FK","vehicle_id: bigint? FK","source_payload: jsonb","created_at, updated_at","decided_at, completed_at"]),
    "Event":("agri_batch_events",["id: bigint PK","external_event_id: unique","external_batch_code: FK","event_type: varchar","payload: jsonb","received_at: timestamptz"])
}
CORE_REL = '''
Warehouse "1" -- "0..*" Vehicle : warehouse_id
Warehouse "0..1" -- "0..*" Device : warehouse_id
Vehicle "0..1" -- "0..*" Device : vehicle_id
Device "1" -- "0..*" Reading : device_id
Device "1" -- "0..*" Simulation : device_id
Device "1" -- "0..*" Alert : device_id
User "0..1" -- "0..*" User : reviewed_by
'''
LOG_REL = '''
Batch "1" -- "1" Operation : batch_id
Operation "1" -- "0..*" Event : external_batch_code
Warehouse "0..1" -- "0..*" Operation : warehouse_id
Vehicle "0..1" -- "0..*" Operation : vehicle_id
'''
def class_source(name, records, relations, title):
    parts=["title "+title, "hide methods", "skinparam classAttributeIconSize 0"]
    for alias,(table,fields) in records.items():
        parts.append(f'class "{table}" as {alias} <<bảng>> {{\n  '+"\n  ".join(fields)+"\n}")
    parts.append(relations)
    puml(name,"\n".join(parts))

def detailed_core():
    c=Canvas(1510,1090,"05a  Lớp chi tiết · Vận hành","Ánh xạ bảng PostgreSQL thành lớp dữ liệu logic")
    pos={"Warehouse":(555,125,400),"Vehicle":(1060,125,405),"Device":(555,420,400),
         "Reading":(45,420,400),"Simulation":(45,740,400),"Alert":(1060,420,405),"User":(1060,765,405)}
    for k,(x,y,w) in pos.items(): c.cls(x,y,w,CORE[k][0],CORE[k][1],"«bảng»")
    for pts in [
        [(955,205),(1060,205)],[(755,302),(755,420)],
        [(1260,302),(1260,360),(875,360),(875,420)],
        [(555,510),(445,510)],[(955,510),(1060,510)],
        [(445,825),(500,825),(500,560),(555,560)],
    ]: c.line(pts,False)
    c.label(966,180,"1 : 0..*")
    c.label(764,344,"0..1 : 0..*")
    c.label(1045,337,"0..1 : 0..*")
    c.label(448,485,"1 : 0..*")
    c.label(960,485,"1 : 0..*")
    c.label(449,695,"1 : 0..*")
    c.text(45,1045,"User.reviewed_by tự tham chiếu users. Dữ liệu mô phỏng lưu riêng theo khóa ghép device_id + slot.",16,MUTED)
    c.save("05a_lop_chi_tiet_van_hanh")
    class_source("05a_lop_chi_tiet_van_hanh",CORE,CORE_REL,"Lớp chi tiết vận hành")

def detailed_logistics():
    c=Canvas(1510,1010,"05b  Lớp chi tiết · Lô hàng","Tách thông tin nông sản, điều phối và sự kiện")
    c.cls(45,130,405,LOG["Batch"][0],LOG["Batch"][1],"«bảng»")
    c.cls(555,130,430,LOG["Operation"][0],LOG["Operation"][1],"«bảng»")
    c.cls(1080,130,385,LOG["Event"][0],LOG["Event"][1],"«bảng»")
    c.cls(555,660,430,CORE["Warehouse"][0],CORE["Warehouse"][1],"«bảng, tham chiếu 05a»")
    c.cls(1080,660,385,CORE["Vehicle"][0],CORE["Vehicle"][1],"«bảng, tham chiếu 05a»")
    for pts in [
        [(450,220),(555,220)],[(985,220),(1080,220)],
        [(725,514),(725,660)],[(925,514),(925,575),(1265,575),(1265,660)],
        [(985,750),(1080,750)]
    ]: c.line(pts,False)
    c.label(452,193,"1 : 1")
    c.label(985,193,"1 : 0..*")
    c.label(735,585,"0..* : 0..1")
    c.label(1090,550,"0..* : 0..1")
    c.label(987,724,"1 : 0..*")
    c.text(45,956,"Sự kiện liên kết qua external_batch_code. Thông tin xe và kho dùng chung với mô hình 05a.",16,MUTED)
    c.save("05b_lop_chi_tiet_lo_hang")
    class_source("05b_lop_chi_tiet_lo_hang",{**LOG,**{k:CORE[k] for k in ["Warehouse","Vehicle"]}},LOG_REL+'\nWarehouse "1" -- "0..*" Vehicle : warehouse_id\n',"Lớp chi tiết lô hàng")

def detailed_all():
    records={**CORE,**LOG}
    class_source("05_lop_chi_tiet",records,CORE_REL+LOG_REL,"Lớp chi tiết Cold Chain")
    # Composite view repeats the shared warehouse and vehicle for readability.
    from xml.etree import ElementTree as ET
    names=["05a_lop_chi_tiet_van_hanh","05b_lop_chi_tiet_lo_hang"]
    images=[Image.open(OUT/(n+".png")).convert("RGB") for n in names]
    combined=Image.new("RGB",(max(i.width for i in images),sum(i.height for i in images)+24*S),"#D8E2EE")
    offset=0
    svg=ET.Element("{http://www.w3.org/2000/svg}svg",{"viewBox":"0 0 1510 2124","width":"1510","height":"2124"})
    for n,im,y in zip(names,images,[0,1114]):
        combined.paste(im,(0,y*S))
        sub=ET.parse(OUT/(n+".svg")).getroot()
        sub.set("x","0"); sub.set("y",str(y))
        svg.append(sub)
    combined.save(OUT/"05_lop_chi_tiet.png",optimize=True)
    ET.ElementTree(svg).write(OUT/"05_lop_chi_tiet.svg",encoding="utf-8",xml_declaration=True)

if __name__ == "__main__":
    deployment()
    components()
    packages()
    domain()
    detailed_core()
    detailed_logistics()
    detailed_all()
    print("Created architecture diagrams in", OUT)
