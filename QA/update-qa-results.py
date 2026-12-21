"""Apply the latest local QA run to the existing Word test plan."""
from pathlib import Path
from collections import Counter
from datetime import datetime
import json
from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph

folder = Path(__file__).resolve().parent
data = json.loads((folder / "local-qa-results.json").read_text(encoding="utf-8"))
results = data["results"]
evidence = {
    "A": [
        "Health trả HTTP 200, success và timestamp.",
        "Đăng nhập ADMIN trả token và role ADMIN.",
        "Mật khẩu sai trả 401.",
        "Thiếu mật khẩu trả 400.",
        "Tài khoản PENDING bị từ chối với 403.",
        "Đăng ký STAFF trả 201; tài khoản được dùng để kiểm tra chờ duyệt.",
        "Đăng ký trùng trả 409.",
        "Đăng ký role ADMIN trả 400.",
        "Mật khẩu ngắn trả 400.",
        "GET /me trả 200 với token và 401 khi thiếu token.",
        "Duyệt trả ACTIVE; đăng nhập STAFF thành công.",
        "Từ chối thành công; đăng nhập tài khoản bị từ chối trả 403.",
        "Danh sách không chứa trường password; cập nhật vai trò tài khoản thử trả 200.",
        "Tự đổi vai trò và tự xóa đều trả 409.",
        "Xóa tài khoản thử trả 200.",
        "USER gọi API xe và tài khoản đều nhận 403.",
        "Đổi mật khẩu trả 200; mật khẩu mới đăng nhập được, mật khẩu cũ trả 401."
    ],
    "B": [
        "Tạo hai kho trả 201; tìm thấy kho theo tên.",
        "Tên kho trùng trả 409.",
        "Vĩ độ 91 trả 400.",
        "Sửa và xóa kho thử không tham chiếu thành công.",
        "Tạo xe ở hai kho trả 201.",
        "Biển số trùng và kho không tồn tại đều trả 400.",
        "Danh sách chỉ trả xe khớp kho và từ khóa.",
        "Sửa và xóa xe thử trả 200.",
        "Tạo thiết bị trả 201.",
        "Token trùng bị từ chối.",
        "Sửa thiết bị thành công; tìm được theo token.",
        "STAFF nhận 403 khi xóa; ADMIN xóa được.",
        "Thiết bị chuyển offline khi bản ghi thử quá 90 giây."
    ],
    "C": [
        "POST telemetry trả 201.",
        "2°C và 8°C được nhận, số cảnh báo không tăng.",
        "9°C tạo một cảnh báo nhiệt độ cao.",
        "1°C tạo một cảnh báo nhiệt độ thấp.",
        "Gửi tiếp nhiệt độ cao không nhân đôi cảnh báo chưa giải quyết.",
        "Nhiệt độ 101°C và độ ẩm 101% đều trả 400.",
        "Phản hồi lưu pin 80% và tốc độ 45 km/h.",
        "Lịch sử thiết bị, tổng hợp và báo cáo đều trả 200.",
        "Trạng thái chuyển ACKNOWLEDGED.",
        "Trạng thái chuyển RESOLVED.",
        "Có ít nhất một cảnh báo OPEN được xác nhận.",
        "Arduino hợp lệ trả 201; token sai trả 401.",
        "Độ ẩm sai trả 400; token thiết bị lạ trả 404.",
        "Có bản ghi mô phỏng và không mô phỏng Arduino."
    ],
    "D": [
        "Đồng bộ thành công qua API Agri giả lập cục bộ.",
        "Yêu cầu lấy hàng mới trả 201.",
        "Gửi lại sự kiện trả 200 với duplicate=true.",
        "Secret sai trả 401; số lượng 0 trả 400.",
        "Danh sách và chi tiết trả 200; địa chỉ nguồn khớp.",
        "Gán kho và xe thành công.",
        "Xe thuộc kho khác bị từ chối 409.",
        "Chuyển PICKED_UP rồi AT_INSPECTION thành công.",
        "Kết quả AUDITED từ nguồn giả lập chuyển sang APPROVED.",
        "Lô chuyển DELIVERED; xe trở lại ACTIVE.",
        "Luồng từ chối và hoàn trả kết thúc RETURNED.",
        "Chuyển trạng thái ngược bị từ chối 409.",
        "Thiếu địa chỉ giao bị từ chối 409.",
        "USER thấy lô thử đang đi cùng biển số xe.",
        "Sau khi nguồn giả lập phục hồi, lô mới được đồng bộ."
    ],
    "U": [
        "Gửi đăng ký qua form, nhận thông báo thành công.",
        "Duyệt qua giao diện; trạng thái trong DB chuyển ACTIVE.",
        "Đổi vai trò và xóa tài khoản thử qua giao diện.",
        "Trang theo dõi không có liên kết quản trị cho USER.",
        "Tìm thấy lô thử theo mã trên trang theo dõi.",
        "Mở form và lưu kho, xe thử thành công.",
        "Danh sách xe theo kho đúng; lựa chọn còn sau 2,5 giây.",
        "Từ khóa tìm xe còn đúng sau 17 giây.",
        "Lô đang vận chuyển xuất hiện; chuyển trạng thái qua API đã kiểm ở D06–D10.",
        "Trang xe hiển thị 6,2°C và độ ẩm 67% của thiết bị thử.",
        "Trang xe hiển thị pin 81% và tốc độ 42 km/h.",
        "",
        "",
        "Nút xác nhận tất cả cập nhật số cảnh báo OPEN về 0.",
        "Trạng thái online và offline khớp bản ghi thử.",
        "Tiêu đề VI/EN khớp trên đăng nhập và sáu trang được kiểm tra.",
        "Ngôn ngữ EN được giữ sau khi tải lại.",
        "Đã thử màn hình 390 px và khôi phục tải sau khi ngắt mạng."
    ]
}
for code, result in results.items():
    if result["status"] == "PASS":
        result["note"] = evidence[code[0]][int(code[1:])-1] or result["note"]
target = folder / "Cold_Chain_QA_Test.docx"
doc = Document(target)
counts = Counter(v["status"] for v in results.values())
seen = set()
for table in doc.tables:
    for row in table.rows[1:]:
        code = row.cells[0].text.split("/")[0].strip()
        if code not in results:
            continue
        seen.add(code)
        result = results[code]
        cell = row.cells[3]
        expected = cell.text.split("\nKết quả thực tế:")[0].strip()
        cell.text = expected
        cell.add_paragraph("Kết quả thực tế: " + result["note"])
        status_paragraph = cell.add_paragraph("Trạng thái: " + result["status"])
        for p in cell.paragraphs:
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1
            for run in p.runs:
                run.font.size = Pt(10)
        color = {"PASS":"008060", "FAIL":"B42318", "BLOCKED":"9A6700"}[result["status"]]
        for run in status_paragraph.runs:
            run.bold = True
            run.font.color.rgb = RGBColor.from_string(color)
if seen != set(results):
    raise RuntimeError("Danh sách mã ca kiểm thử không khớp tài liệu.")

def insert_before(anchor, text, style=None):
    element = OxmlElement("w:p")
    anchor._p.addprevious(element)
    p = Paragraph(element, anchor._parent)
    if style: p.style = style
    p.add_run(text)

# Replace the previous run summary if the document is updated again.
for p in list(doc.paragraphs):
    if p.text.startswith("KẾT QUẢ ĐỢT CHẠY LOCAL") or p.text.startswith("Phạm vi đợt chạy này") or p.text.startswith("Ca cần xử lý hoặc kiểm tra bổ sung"):
        p._p.getparent().remove(p._p)
anchor = next(p for p in doc.paragraphs if p.text.startswith("1. Mục tiêu"))
stamp = datetime.fromisoformat(data["date"].replace("Z", "+00:00")).strftime("%Y-%m-%d %H:%M UTC")
insert_before(anchor, "KẾT QUẢ ĐỢT CHẠY LOCAL — " + stamp, "Heading 1")
insert_before(anchor, f"Tổng {len(results)} ca. PASS {counts['PASS']}, FAIL {counts['FAIL']}, BLOCKED {counts['BLOCKED']}. Kết quả chi tiết nằm ở từng ca bên dưới.")
insert_before(anchor, "Phạm vi đợt chạy này gồm API trên PostgreSQL 17 local tách biệt và giao diện Chrome headless. Agri Audit dùng máy chủ giả lập cục bộ, Arduino dùng yêu cầu HTTP thử và telemetry mô phỏng được bật. Chưa xác minh Render, Neon, phần cứng hoặc âm thanh trên thiết bị thật.")
special = [f"{k} ({v['status']})" for k,v in sorted(results.items()) if v["status"] != "PASS"]
insert_before(anchor, "Ca cần xử lý hoặc kiểm tra bổ sung: " + (", ".join(special) or "không có ca thất bại hoặc bị chặn") + ".")
for p in doc.paragraphs:
    if p.text.startswith("Tài liệu dùng để kiểm tra bản triển khai"):
        p.text = "Tài liệu ghi kế hoạch và kết quả kiểm thử Cold Chain. Trạng thái từng ca phản ánh đợt chạy local được ghi bên dưới. Kết quả không đại diện cho môi trường triển khai thực tế."
    if p.text.startswith("Với mỗi ca, ghi PASS"):
        p.text = "PASS khi các kiểm tra đã thực hiện khớp mong đợi, FAIL khi có sai lệch, BLOCKED khi thiếu điều kiện kiểm chứng. Lưu bằng chứng đã che thông tin nhạy cảm. Có thể chạy lại bằng QA/run-local-qa.ps1 trên máy Windows có PostgreSQL 17, Node.js và Chrome."
doc.save(target)
print("Updated", target.name, dict(counts))
