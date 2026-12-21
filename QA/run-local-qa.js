// Run through run-local-qa.ps1. All writes target the disposable local cluster.
const { spawn } = require("child_process");
const fs = require("fs");
const path = require("path");
const os = require("os");
const http = require("http");
const crypto = require("crypto");
const { Pool } = require("../Backend/node_modules/pg");
const bcrypt = require("../Backend/node_modules/bcryptjs");
const root = path.resolve(__dirname, "..");
const base = "http://127.0.0.1:55438";
const password = "QA-only-" + crypto.randomBytes(16).toString("hex");
const secret = crypto.randomBytes(32).toString("hex");
const db = new Pool({host:"127.0.0.1", port:55439, user:"qa_runner", database:"coldchain_qa"});
const results = {};
const sleep = ms => new Promise(r => setTimeout(r, ms));
function check(value, message) { if (!value) throw new Error(message); }
async function test(id, fn) {
    try { const note = await fn(); results[id] = {status:"PASS", note:typeof note === "string" ? note : "Các điều kiện đã kiểm tra đều đạt."}; }
    catch (e) { results[id] = {status:"FAIL", note:String(e.message).slice(0,350)}; }
    console.log(id, results[id].status);
}
function blocked(id, why) { results[id] = {status:"BLOCKED", note:why}; }
async function request(method, url, body, token, headers = {}) {
    const response = await fetch(base + url, {method, headers:{
        "Content-Type":"application/json", ...(token ? {Authorization:"Bearer "+token} : {}), ...headers
    }, ...(body === undefined ? {} : {body:JSON.stringify(body)})});
    let data; try { data = await response.json(); } catch { data = {}; }
    return {status:response.status, body:data};
}
async function expect(method, url, body, token, code, headers) {
    const r = await request(method,url,body,token,headers);
    check(r.status === code, `HTTP ${r.status}; mong đợi ${code}. ${r.body.message || ""}`);
    return r.body.data;
}
let admin, staff, user, pendingId, staffId, userId, wh, wh2, vehicle, vehicle2, device, batchId;
let sourceBatches = [], sourceFail = false, sourceCalls = 0;
const sourceBatch = {batch_code:"QA-POLL-001", product_name:"Cà rốt", product_type:"Nông sản",
    origin:"Đà Lạt", quantity:10, unit:"kg", farmer_id:3, producer_name:"QA Farmer",
    status:"UNVERIFIED", destination:"Hà Nội"};
const mock = http.createServer((req,res) => {
    res.setHeader("Content-Type","application/json");
    if (sourceFail) { res.writeHead(503); return res.end("{}"); }
    if (req.url === "/auth/login-auditor") return res.end(JSON.stringify({access_token:"local-mock-token"}));
    if (req.url === "/batches") { sourceCalls++; return res.end(JSON.stringify(sourceBatches)); }
    res.writeHead(404); res.end("{}");
});
let app, chrome, cdp, chromeDir;
async function waitFor(fn, timeout=12000) {
    const end=Date.now()+timeout; let last;
    while(Date.now()<end) { try { const x=await fn(); if(x) return x; } catch(e){last=e;} await sleep(200); }
    throw new Error(last ? "Hết thời gian chờ: "+last.message : "Hết thời gian chờ.");
}
async function browserStart() {
    const exe = "C:/Program Files/Google/Chrome/Application/chrome.exe";
    check(fs.existsSync(exe),"Không tìm thấy Chrome.");
    chromeDir=fs.mkdtempSync(path.join(os.tmpdir(),"coldchain-chrome-"));
    chrome=spawn(exe,["--headless=new","--no-sandbox","--disable-gpu","--disable-extensions","--disable-background-networking","--no-first-run","--no-default-browser-check",
        "--remote-debugging-port=59231","--user-data-dir="+chromeDir,"about:blank"],{stdio:"ignore",windowsHide:true});
    const targets=await waitFor(async()=>{const r=await fetch("http://127.0.0.1:59231/json/list");return (await r.json()).find(x=>x.type==="page"&&x.url==="about:blank");},45000);
    cdp=new WebSocket(targets.webSocketDebuggerUrl);
    await new Promise((resolve,reject)=>{cdp.onopen=resolve;cdp.onerror=reject;});
    let seq=0; const pending=new Map();
    cdp.onmessage=ev=>{const m=JSON.parse(ev.data); if(m.method==="Page.javascriptDialogOpening"){cdp.send(JSON.stringify({id:0,method:"Page.handleJavaScriptDialog",params:{accept:true}}));} if(m.id && pending.has(m.id)){const [resolve,reject]=pending.get(m.id);pending.delete(m.id);m.error?reject(new Error(m.error.message)):resolve(m.result);}};
    const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq;pending.set(id,[resolve,reject]);cdp.send(JSON.stringify({id,method,params}));setTimeout(()=>{if(pending.delete(id))reject(new Error("CDP timeout"));},10000).unref();});
    const evaluate=async expression=>{const r=await send("Runtime.evaluate",{expression,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw new Error("Lỗi JavaScript khi thao tác giao diện.");return r.result.value;};
    const navigate=async url=>{await send("Page.navigate",{url:base+url});await waitFor(async()=>await evaluate("document.readyState === 'complete' && location.href === "+JSON.stringify(base+url)));await sleep(650);};
    const click=async sel=>evaluate(`(()=>{const e=document.querySelector(${JSON.stringify(sel)});if(!e)throw Error("Không tìm thấy phần tử");e.click();return true})()`);
    const has=async sel=>evaluate(`!!document.querySelector(${JSON.stringify(sel)})`);
    const session=async token=>evaluate(`(()=>{localStorage.setItem("coldchain_token",${JSON.stringify(token)});localStorage.setItem("coldchain_user",JSON.stringify(${JSON.stringify({role:token===user?"USER":token===staff?"STAFF":"ADMIN",username:"qa"})}));return true})()`);
    await send("Page.enable");
    return {evaluate,navigate,click,has,session,send};
}
async function main() {
    await new Promise((r,j)=>mock.listen(55440,"127.0.0.1",e=>e?j(e):r()));
    const hash=await bcrypt.hash(password,10);
    await db.query("INSERT INTO users(id,username,email,password,full_name,role,status) VALUES (1,'qa_admin','qa_admin@example.test',$1,'QA Admin','ADMIN','ACTIVE')",[hash]);
    app=spawn(process.execPath,["Backend/app.js"],{cwd:root,windowsHide:true,stdio:["ignore","pipe","pipe"],env:{
        ...process.env, PORT:"55438", DATABASE_URL:"postgresql://qa_runner@127.0.0.1:55439/coldchain_qa",
        JWT_SECRET:secret, ARDUINO_INGEST_TOKEN:secret, ARDUINO_DEVICE_TOKEN:"QA-ARDUINO",
        ARDUINO_WAREHOUSE_ID:"", ARDUINO_VEHICLE_ID:"", AGRI_WEBHOOK_SECRET:secret,
        AGRI_AUDIT_API_URL:"http://127.0.0.1:55440", AGRI_AUDIT_AUDITOR_IDENTIFIER:"qa",
        AGRI_AUDIT_AUDITOR_PASSWORD:password, AGRI_AUDIT_POLL_INTERVAL_MS:"2000",
        TELEMETRY_SIMULATOR_ENABLED:"true", TELEMETRY_SIMULATOR_DEVICE_LIMIT:"1", TELEMETRY_SIMULATOR_INTERVAL_MS:"1000"
    }});
    let appErrors=[]; app.stdout.resume(); app.stderr.on("data",b=>{appErrors.push(String(b).replaceAll(password,"[redacted]").replaceAll(secret,"[redacted]"));if(appErrors.length>30)appErrors.shift();});
    await waitFor(async()=>{const r=await fetch(base+"/api/health");return r.ok;});
    await test("A01",async()=>{const r=await request("GET","/api/health");check(r.status===200&&r.body.success&&r.body.timestamp,"Healthcheck không hợp lệ.");});
    await test("A02",async()=>{const d=await expect("POST","/api/auth/login",{username:"qa_admin",password},null,200);admin=d.token;check(d.user.role==="ADMIN","Sai vai trò.");});
    await test("A03",()=>expect("POST","/api/auth/login",{username:"qa_admin",password:"wrong"},null,401));
    await test("A04",()=>expect("POST","/api/auth/login",{username:"qa_admin"},null,400));
    const reg=(name,role)=>({full_name:"QA "+name,username:name,email:name+"@example.test",password,role});
    await test("A06",async()=>{await expect("POST","/api/auth/register",reg("qa_staff","STAFF"),null,201);});
    await test("A05",()=>expect("POST","/api/auth/login",{username:"qa_staff",password},null,403));
    await test("A07",()=>expect("POST","/api/auth/register",reg("qa_staff","STAFF"),null,409));
    await test("A08",()=>expect("POST","/api/auth/register",reg("qa_bad","ADMIN"),null,400));
    await test("A09",()=>expect("POST","/api/auth/register",{...reg("qa_bad","USER"),password:"short"},null,400));
    await test("A11",async()=>{
        const list=await expect("GET","/api/auth/registration-requests",undefined,admin,200);
        staffId=list.find(x=>x.username==="qa_staff").id;
        const d=await expect("PATCH",`/api/auth/users/${staffId}/approval`,{decision:"APPROVE",role:"STAFF"},admin,200);
        check(d.status==="ACTIVE","Chưa ACTIVE.");
        staff=(await expect("POST","/api/auth/login",{username:"qa_staff",password},null,200)).token;
    });
    await test("A12",async()=>{
        await expect("POST","/api/auth/register",reg("qa_reject","USER"),null,201);
        const list=await expect("GET","/api/auth/registration-requests",undefined,admin,200);
        const id=list.find(x=>x.username==="qa_reject").id;
        await expect("PATCH",`/api/auth/users/${id}/approval`,{decision:"REJECT"},admin,200);
        await expect("POST","/api/auth/login",{username:"qa_reject",password},null,403);
    });
    await expect("POST","/api/auth/register",reg("qa_user","USER"),null,201);
    userId=(await expect("GET","/api/auth/registration-requests",undefined,admin,200)).find(x=>x.username==="qa_user").id;
    await expect("PATCH",`/api/auth/users/${userId}/approval`,{decision:"APPROVE",role:"USER"},admin,200);
    user=(await expect("POST","/api/auth/login",{username:"qa_user",password},null,200)).token;
    await test("A10",async()=>{await expect("GET","/api/auth/me",undefined,user,200);await expect("GET","/api/auth/me",undefined,null,401);});
    await test("A13",async()=>{
        await expect("POST","/api/auth/register",reg("qa_role","USER"),null,201);
        const list=await expect("GET","/api/auth/users",undefined,admin,200);
        check(!list.some(x=>"password" in x),"Lộ trường mật khẩu.");
        const id=list.find(x=>x.username==="qa_role").id;
        await expect("PATCH",`/api/auth/users/${id}/role`,{role:"STAFF"},admin,200);
    });
    await test("A14",async()=>{await expect("PATCH","/api/auth/users/1/role",{role:"USER"},admin,409);await expect("DELETE","/api/auth/users/1",undefined,admin,409);});
    await test("A15",async()=>{const list=await expect("GET","/api/auth/users",undefined,admin,200);await expect("DELETE","/api/auth/users/"+list.find(x=>x.username==="qa_role").id,undefined,admin,200);});
    await test("A16",async()=>{await expect("GET","/api/vehicles",undefined,user,403);await expect("GET","/api/auth/users",undefined,user,403);});
    await test("A17",async()=>{await expect("PUT","/api/auth/change-password",{current_password:password,new_password:password+"new"},user,200);await expect("POST","/api/auth/login",{username:"qa_user",password:password+"new"},null,200);await expect("POST","/api/auth/login",{username:"qa_user",password},null,401);});
    await test("B01",async()=>{
        wh=await expect("POST","/api/warehouses",{warehouse_name:"QA Warehouse A",status:"ACTIVE"},staff,201);
        wh2=await expect("POST","/api/warehouses",{warehouse_name:"QA Warehouse B",status:"ACTIVE"},staff,201);
        const list=await expect("GET","/api/warehouses?search=Warehouse%20A",undefined,staff,200);
        check(list.some(x=>x.id===wh.id),"Không tìm thấy kho.");
    });
    await test("B02",()=>expect("POST","/api/warehouses",{warehouse_name:"QA Warehouse A"},staff,409));
    await test("B03",()=>expect("POST","/api/warehouses",{warehouse_name:"QA Invalid",latitude:91,longitude:105},staff,400));
    await test("B04",async()=>{const w=await expect("POST","/api/warehouses",{warehouse_name:"QA Delete"},staff,201);await expect("PUT","/api/warehouses/"+w.id,{warehouse_name:"QA Delete Updated",status:"ACTIVE"},staff,200);await expect("DELETE","/api/warehouses/"+w.id,undefined,admin,200);});
    await test("B05",async()=>{vehicle=await expect("POST","/api/vehicles",{license_plate:"QA-0001",warehouse_id:wh.id,status:"ACTIVE"},staff,201);vehicle2=await expect("POST","/api/vehicles",{license_plate:"QA-0002",warehouse_id:wh2.id,status:"ACTIVE"},staff,201);});
    await test("B06",async()=>{await expect("POST","/api/vehicles",{license_plate:"QA-0001",warehouse_id:wh.id},staff,400);await expect("POST","/api/vehicles",{license_plate:"QA-9999",warehouse_id:999999},staff,400);});
    await test("B07",async()=>{const list=await expect("GET",`/api/vehicles?warehouse_id=${wh.id}&search=QA-0001`,undefined,staff,200);check(list.length===1&&list[0].id===vehicle.id,"Lọc xe sai.");});
    await test("B08",async()=>{const v=await expect("POST","/api/vehicles",{license_plate:"QA-DEL",warehouse_id:wh.id},staff,201);await expect("PUT","/api/vehicles/"+v.id,{license_plate:"QA-DEL2",warehouse_id:wh.id,status:"ACTIVE"},staff,200);await expect("DELETE","/api/vehicles/"+v.id,undefined,admin,200);});
    await test("B09",async()=>{device=await expect("POST","/api/devices",{device_token:"QA-SENSOR",warehouse_id:wh.id,status:"ACTIVE"},staff,201);});
    await test("B10",async()=>{const r=await request("POST","/api/devices",{device_token:"QA-SENSOR",warehouse_id:wh.id},staff);check([400,409].includes(r.status),`Trùng token trả HTTP ${r.status}.`);});
    await test("B11",async()=>{await expect("PUT","/api/devices/"+device.id,{device_token:"QA-SENSOR",warehouse_id:wh.id,status:"ACTIVE"},staff,200);const list=await expect("GET","/api/devices?search=QA-SENSOR",undefined,staff,200);check(list.some(x=>x.id===device.id),"Lọc thiết bị sai.");});
    await test("B12",async()=>{const d=await expect("POST","/api/devices",{device_token:"QA-DELETE",warehouse_id:wh.id},staff,201);await expect("DELETE","/api/devices/"+d.id,undefined,staff,403);await expect("DELETE","/api/devices/"+d.id,undefined,admin,200);});
    const telemetry=(temperature,extra={})=>({device_id:device.id,temperature,humidity:65,...extra});
    await test("C01",()=>expect("POST","/api/data",telemetry(5),staff,201));
    await test("C02",async()=>{const before=await db.query("SELECT count(*) FROM alert WHERE device_id=$1",[device.id]);for(const n of [2,8])await expect("POST","/api/data",telemetry(n),staff,201);const after=await db.query("SELECT count(*) FROM alert WHERE device_id=$1",[device.id]);check(before.rows[0].count===after.rows[0].count,"Có cảnh báo ở biên an toàn.");});
    await test("C03",async()=>{await expect("POST","/api/data",telemetry(9),staff,201);const q=await db.query("SELECT id FROM alert WHERE device_id=$1 AND alert_type='NHIỆT ĐỘ QUÁ CAO'",[device.id]);check(q.rowCount===1,"Thiếu cảnh báo cao.");});
    await test("C04",async()=>{await expect("POST","/api/data",telemetry(1),staff,201);const q=await db.query("SELECT id FROM alert WHERE device_id=$1 AND alert_type='NHIỆT ĐỘ QUÁ THẤP'",[device.id]);check(q.rowCount===1,"Thiếu cảnh báo thấp.");});
    await test("C05",async()=>{await expect("POST","/api/data",telemetry(9.5),staff,201);const q=await db.query("SELECT count(*) FROM alert WHERE device_id=$1 AND alert_type='NHIỆT ĐỘ QUÁ CAO'",[device.id]);check(q.rows[0].count==="1","Cảnh báo bị lặp.");});
    await test("C06",async()=>{await expect("POST","/api/data",telemetry(101),staff,400);await expect("POST","/api/data",telemetry(5,{humidity:101}),staff,400);});
    await test("C07",async()=>{const d=await expect("POST","/api/data",telemetry(5,{battery_percent:80,speed_kmh:45}),staff,201);check(Number(d.battery_percent)===80&&Number(d.speed_kmh)===45,"Thiếu pin hoặc tốc độ.");});
    await test("C08",async()=>{for(const url of ["/api/data/device/"+device.id,"/api/data/summary","/api/data/reports"])await expect("GET",url,undefined,staff,200);});
    const alerts=await expect("GET","/api/alerts?device_id="+device.id,undefined,staff,200);
    const alertId=alerts[0].id;
    await test("C09",async()=>{const d=await expect("PATCH",`/api/alerts/${alertId}/status`,{status:"ACKNOWLEDGED"},staff,200);check(d.status==="ACKNOWLEDGED","Sai trạng thái.");});
    await test("C10",async()=>{const d=await expect("PATCH",`/api/alerts/${alertId}/status`,{status:"RESOLVED"},staff,200);check(d.status==="RESOLVED","Chưa giải quyết.");});
    await test("C11",async()=>{const d=await expect("POST","/api/alerts/acknowledge-all",{},staff,200);check(d.acknowledged_count>=1,"Không xác nhận cảnh báo OPEN.");});
    await test("C12",async()=>{const url="/api/integrations/arduino/telemetry";await expect("POST",url,{device_token:"QA-ARDUINO",temperature:5,humidity:0},null,201,{"x-arduino-token":secret});await expect("POST",url,{temperature:5},null,401,{"x-arduino-token":"wrong"});});
    await test("C13",async()=>{const url="/api/integrations/arduino/telemetry";await expect("POST",url,{device_token:"QA-ARDUINO",temperature:5,humidity:101},null,400,{"x-arduino-token":secret});await expect("POST",url,{device_token:"QA-UNKNOWN",temperature:5},null,404,{"x-arduino-token":secret});});
    await test("C14",async()=>{await waitFor(async()=>{const q=await db.query("SELECT count(*) FROM telemetry_simulation");return Number(q.rows[0].count)>0;});const q=await db.query("SELECT count(*) FROM telemetry_simulation t JOIN device d ON d.id=t.device_id WHERE d.device_token LIKE '%ARDUINO%'");check(q.rows[0].count==="0","Arduino bị mô phỏng.");});
    sourceBatches=[sourceBatch];
    await test("D01",async()=>{await waitFor(async()=>{const q=await db.query("SELECT batch_id FROM cold_chain_batch_operations WHERE external_batch_code='QA-POLL-001'");if(q.rowCount){batchId=q.rows[0].batch_id;return true;}});check(sourceCalls>0,"Không gọi nguồn giả lập.");return "Đồng bộ thành công qua API Agri giả lập cục bộ.";});
    const pickup={event_id:"qa-event-1",batch_code:"QA-EVENT-001",product_name:"Cam",product_type:"Nông sản",origin:"Đắk Lắk",quantity:10,unit:"kg"};
    const hdr={"x-agri-webhook-secret":secret};
    await test("D02",()=>expect("POST","/api/integrations/agri/batches/pickup-requests",pickup,null,201,hdr));
    await test("D03",async()=>{const r=await request("POST","/api/integrations/agri/batches/pickup-requests",pickup,null,hdr);check(r.status===200&&r.body.duplicate,"Không nhận diện sự kiện lặp.");});
    await test("D04",async()=>{await expect("POST","/api/integrations/agri/batches/pickup-requests",pickup,null,401,{"x-agri-webhook-secret":"wrong"});await expect("POST","/api/integrations/agri/batches/pickup-requests",{...pickup,quantity:0},null,400,hdr);});
    await test("D05",async()=>{await expect("GET","/api/agri-batches",undefined,staff,200);const d=await expect("GET","/api/agri-batches/"+batchId,undefined,staff,200);check(d.consumption_address==="Hà Nội","Sai địa chỉ nguồn.");});
    const transition=(status,extra={})=>expect("PATCH",`/api/agri-batches/${batchId}/logistics-status`,{logistics_status:status,...extra},staff,200);
    await test("D06",async()=>{const d=await transition("PICKUP_ASSIGNED",{warehouse_id:wh.id,vehicle_id:vehicle.id});check(d.vehicle_id===vehicle.id,"Gán xe thất bại.");});
    await test("D07",async()=>{const list=await expect("GET","/api/agri-batches",undefined,staff,200);const id=list.find(x=>x.external_batch_code===pickup.batch_code).id;await expect("PATCH",`/api/agri-batches/${id}/logistics-status`,{logistics_status:"PICKUP_ASSIGNED",warehouse_id:wh.id,vehicle_id:vehicle2.id},staff,409);});
    await test("D08",async()=>{await transition("PICKED_UP");await transition("AT_INSPECTION");});
    await test("D09",async()=>{sourceBatches=[{...sourceBatch,status:"AUDITED",consumption_address:"Hà Nội"}];await waitFor(async()=>{const q=await db.query("SELECT inspection_decision FROM cold_chain_batch_operations WHERE batch_id=$1",[batchId]);return q.rows[0]?.inspection_decision==="APPROVED";});});
    await test("D10",async()=>{await transition("OUT_FOR_DELIVERY");const d=await transition("DELIVERED");check(d.logistics_status==="DELIVERED","Chưa giao.");const v=await expect("GET","/api/vehicles/"+vehicle.id,undefined,staff,200);check(v.status==="ACTIVE","Xe chưa trở lại ACTIVE.");});
    await test("D11",async()=>{const p={...pickup,event_id:"qa-event-2",batch_code:"QA-RETURN"};const d=await expect("POST","/api/integrations/agri/batches/pickup-requests",p,null,201,hdr);const tr=(status,extra={})=>expect("PATCH",`/api/agri-batches/${d.id}/logistics-status`,{logistics_status:status,...extra},staff,200);await tr("PICKUP_ASSIGNED",{warehouse_id:wh.id,vehicle_id:vehicle.id});await tr("PICKED_UP");await tr("AT_INSPECTION");await expect("POST","/api/integrations/agri/batches/QA-RETURN/inspection-decision",{event_id:"qa-decision-2",batch_code:"QA-RETURN",decision:"REJECTED",reason:"QA test"},null,200,hdr);await tr("OUT_FOR_RETURN");const end=await tr("RETURNED");check(end.logistics_status==="RETURNED","Chưa hoàn trả.");});
    await test("D12",()=>expect("PATCH",`/api/agri-batches/${batchId}/logistics-status`,{logistics_status:"PICKUP_ASSIGNED"},staff,409));
    await test("D13",async()=>{const p={...pickup,event_id:"qa-event-3",batch_code:"QA-NO-ADDRESS"};const d=await expect("POST","/api/integrations/agri/batches/pickup-requests",p,null,201,hdr);const tr=(status,extra={})=>expect("PATCH",`/api/agri-batches/${d.id}/logistics-status`,{logistics_status:status,...extra},staff,200);await tr("PICKUP_ASSIGNED",{warehouse_id:wh.id,vehicle_id:vehicle.id});await tr("PICKED_UP");await tr("AT_INSPECTION");await db.query("UPDATE cold_chain_batch_operations SET inspection_decision='APPROVED', logistics_status='DELIVERY_READY', consumption_address=NULL WHERE batch_id=$1",[d.id]);await expect("PATCH",`/api/agri-batches/${d.id}/logistics-status`,{logistics_status:"OUT_FOR_DELIVERY"},staff,409);});
    // Keep a moving test batch for browser checks.
    const moving=await expect("POST","/api/integrations/agri/batches/pickup-requests",{...pickup,event_id:"qa-event-ui",batch_code:"QA-UI-MOVING"},null,201,hdr);
    await expect("PATCH",`/api/agri-batches/${moving.id}/logistics-status`,{logistics_status:"PICKUP_ASSIGNED",warehouse_id:wh2.id,vehicle_id:vehicle2.id},staff,200);
    await test("D14",async()=>{const list=await expect("GET","/api/tracking",undefined,user,200);check(list.some(x=>x.external_batch_code==="QA-UI-MOVING"&&x.license_plate),"Thiếu lô đang vận chuyển.");});
    await test("D15",async()=>{sourceFail=true;await sleep(2500);sourceFail=false;sourceBatches=[...sourceBatches,{...sourceBatch,batch_code:"QA-RECOVER"}];await waitFor(async()=>{const q=await db.query("SELECT 1 FROM cold_chain_batch_operations WHERE external_batch_code='QA-RECOVER'");return q.rowCount>0;});return "Nguồn giả lập lỗi rồi phục hồi; dữ liệu mới được đồng bộ.";});
    await test("B13",async()=>{
        const d=await expect("POST","/api/devices",{device_token:"QA-OFFLINE",warehouse_id:wh2.id},staff,201);
        let list=await expect("GET","/api/devices?search=QA-OFFLINE",undefined,staff,200);
        check(!list[0].is_online,"Thiết bị chưa gửi vẫn online.");
        await expect("POST","/api/data",{device_id:d.id,temperature:5,humidity:60},staff,201);
        list=await expect("GET","/api/devices?search=QA-OFFLINE",undefined,staff,200);
        check(list[0].is_online,"Thiết bị có bản ghi mới chưa online.");
        await db.query("UPDATE data SET created_at=CURRENT_TIMESTAMP - INTERVAL '100 seconds' WHERE device_id=$1",[d.id]);
        list=await expect("GET","/api/devices?search=QA-OFFLINE",undefined,staff,200);
        check(!list[0].is_online,"Thiết bị quá hạn vẫn online.");
        return "Kiểm tra cửa sổ 90 giây bằng bản ghi thử đã điều chỉnh thời gian.";
    });
    const cargoSensor=await expect("POST","/api/devices",{device_token:"QA-CARGO",vehicle_id:vehicle2.id,status:"ACTIVE"},staff,201);
    await expect("POST","/api/data",{device_id:cargoSensor.id,temperature:6.2,humidity:67,battery_percent:81,speed_kmh:42},staff,201);
    const freeVehicle=await expect("POST","/api/vehicles",{license_plate:"QA-FREE",warehouse_id:wh.id},staff,201);
    await expect("POST","/api/data",telemetry(10),staff,201);
    const chartSensor=await expect("POST","/api/devices",{device_token:"QA-CHART",warehouse_id:wh2.id,status:"ACTIVE"},staff,201);
    await expect("POST","/api/data",{device_id:chartSensor.id,temperature:9,humidity:65},staff,201);
    await uiTests({freeVehicle,chartSensor});
}

async function uiTests({freeVehicle,chartSensor}) {
    const ids=Array.from({length:18},(_,i)=>"U"+String(i+1).padStart(2,"0"));
    let b;
    try { b=await browserStart(); }
    catch(e){ for(const id of ids) blocked(id,"Không khởi động được Chrome headless: "+e.message); return; }
    const {evaluate:ev,navigate:go,click,has,session,send}=b;
    const ensure=async(sel)=>{await waitFor(()=>has(sel),8000);};
    const set=async(sel,val)=>ev(`(()=>{const e=document.querySelector(${JSON.stringify(sel)});if(!e)throw Error("Thiếu trường");e.value=${JSON.stringify(val)};e.dispatchEvent(new Event("input",{bubbles:true}));e.dispatchEvent(new Event("change",{bubbles:true}));return true})()`);
    const text=async(sel)=>ev(`document.querySelector(${JSON.stringify(sel)})?.textContent || ""`);
    const loginAs=async token=>{await go("/api/health");await ev("localStorage.clear(); sessionStorage.clear(); true");await session(token);};
    const local=async()=>loginAs(admin);
    await test("U01",async()=>{
        await go("/login.html");await click("#show-register-tab");await ensure("#register-form");
        const visible=await ev("!document.querySelector('#register-view').hidden");check(visible,"Form đăng ký không mở.");
        await set("#register-full-name","QA UI");await set("#register-username","qa_ui_pending");
        await set("#register-email","qa_ui_pending@example.test");await set("#register-password",password);
        await set("#register-confirm-password",password);await click("#register-submit-btn");
        await waitFor(async()=>!!(await text("#register-success")).trim());
    });
    await test("U02",async()=>{
        await local();await go("/pages/user-approvals.html");
        await ensure('[data-action="approve"]');await click('[data-action="approve"]');
        await waitFor(async()=>{const q=await db.query("SELECT status FROM users WHERE username='qa_ui_pending'");return q.rows[0]?.status==="ACTIVE";});
    });
    await test("U03",async()=>{
        await go("/pages/user-approvals.html");await ensure('[data-action="save-role"]');
        const target=await db.query("SELECT id FROM users WHERE username='qa_ui_pending'");
        const id=target.rows[0].id;
        const sel=`button[data-action="save-role"][data-user-id="${id}"]`;
        await ev(`document.querySelector(${JSON.stringify(sel)}).closest("tr").querySelector("select").value="USER"; true`);
        await click(sel);await waitFor(async()=>{const q=await db.query("SELECT role FROM users WHERE id=$1",[id]);return q.rows[0]?.role==="USER";});
        await click(`button[data-action="delete"][data-user-id="${id}"]`);
        await waitFor(async()=>{const q=await db.query("SELECT 1 FROM users WHERE id=$1",[id]);return !q.rowCount;});
    });
    await test("U04",async()=>{await loginAs(user);await go("/pages/tracking.html");await ensure("#tracking-body");check(!(await has('.sidebar a[href*="user-approvals"]')),"Người dùng thấy liên kết quản trị.");});
    await test("U05",async()=>{await set("#tracking-search","QA-UI-MOVING");await waitFor(async()=> (await text("#tracking-body")).includes("QA-UI-MOVING"));});
    await test("U06",async()=>{
        await loginAs(staff);await go("/pages/warehouses.html");
        await ensure("#btn-open-add-modal");await click("#btn-open-add-modal");
        check(await ev("document.querySelector('#add-warehouse-modal').classList.contains('active')"),"Hộp thoại thêm kho không mở.");
        await set("#new-wh-name","QA UI Warehouse");await click('#add-warehouse-form [type="submit"]');
        await waitFor(async()=>{const q=await db.query("SELECT 1 FROM warehouse WHERE warehouse_name='QA UI Warehouse'");return q.rowCount>0;});
        await go("/pages/vehicles.html");
        await ensure("#add-vehicle-modal");
        await ev("openAddVehicleModal()");check(await ev("document.querySelector('#add-vehicle-modal').classList.contains('active')"),"Hộp thoại thêm xe không mở.");
        await set("#new-veh-plate","QA-UI-VEH");await set("#new-veh-wh",wh.id);await click('#add-vehicle-form [type="submit"]');
        await waitFor(async()=>{const q=await db.query("SELECT 1 FROM delivery_vehicle WHERE license_plate='QA-UI-VEH'");return q.rowCount>0;});
    });
    await test("U07",async()=>{
        await go("/pages/agri-batches.html");await ensure(".batch-assignment-warehouse");
        const sel=".batch-assignment-warehouse";await set(sel,wh.id);
        const options=await ev("Array.from(document.querySelector('.batch-assignment-vehicle').options).map(o=>o.value).filter(Boolean)");
        check(options.includes(String(freeVehicle.id))&&!options.includes(String(vehicle2.id)),"Danh sách xe chưa lọc theo kho.");
        await sleep(2500);check(await ev("document.querySelector('.batch-assignment-warehouse')?.value")===String(wh.id),"Làm mới mất lựa chọn kho.");
    });
    await test("U08",async()=>{await go("/pages/vehicles.html");await ensure("#veh-search-input");await set("#veh-search-input","QA-0001");await sleep(17000);const s=await text("#fleet-nodes-list");check(s.includes("QA-0001")&&!s.includes("QA-0002"),"Bộ lọc xe bị mất khi làm mới.");});
    await test("U09",async()=>{await go("/pages/agri-batches.html");await ensure("#batch-table-body");check((await text("#batch-table-body")).includes("QA-UI-MOVING"),"Thiếu lô vận chuyển.");return "Hiển thị trạng thái lô đã chuyển qua API; chuyển trạng thái đã kiểm tra ở D06–D10.";});
    const selectCargo=async()=>{await go("/pages/vehicles.html");await waitFor(async()=> (await text("#fleet-nodes-list")).includes("QA-0002"));await ev("Array.from(document.querySelectorAll('.fleet-node-item')).find(e=>e.textContent.includes('QA-0002')).click(); true");};
    await test("U10",async()=>{await selectCargo();await waitFor(async()=> (await text("#v-stat-temp")).includes("6.2"));check((await text("#v-stat-hum")).includes("67"),"Sai độ ẩm hàng.");});
    await test("U11",async()=>{await selectCargo();await waitFor(async()=> (await text("#v-stat-battery")).includes("81"));check((await text("#v-stat-speed")).includes("42"),"Sai tốc độ.");});
    await test("U12",async()=>{
        try {
            await go("/pages/devices-detail.html?id="+chartSensor.id);
            await waitFor(async()=> /EXCURSION|VƯỢT NGƯỠNG/.test(await text("#detail-raw-tbody")));
        } catch (error) {
            const detail=await ev("JSON.stringify({page:location.pathname,ready:document.readyState,chart:typeof Chart,rows:document.querySelector('#detail-raw-tbody')?.textContent.trim().slice(0,180)})");
            throw new Error("Không thấy lịch sử vượt ngưỡng. Chẩn đoán: "+detail);
        }
        check(await has("#deviceDetailChart"),"Thiếu vùng biểu đồ.");
        check(await ev("typeof currentChart !== 'undefined' && !!currentChart"),"Biểu đồ chưa dựng; typeof Chart = "+await ev("typeof Chart")+". Trang sử dụng Chart.js từ CDN.");
        return "Lịch sử vượt ngưỡng và biểu đồ thiết bị đã hiển thị.";
    });
    try {
        await local();await go("/pages/alerts.html");
        await waitFor(async()=> (await text("#alerts-queue-tbody")).includes("QA-CHART"));
        blocked("U13","Danh sách cảnh báo đã hiển thị; cần kiểm tra âm thanh nghe được và thao tác chuông trên thiết bị thật.");
    } catch(e) { results.U13={status:"FAIL",note:"Không xác minh được cảnh báo trên giao diện: "+e.message}; }
    await test("U14",async()=>{
        await local();await go("/pages/alerts.html");await ensure("#acknowledge-all-btn");
        await click("#acknowledge-all-btn");await waitFor(async()=>{const q=await db.query("SELECT count(*) FROM alert WHERE status='OPEN'");return q.rows[0].count==="0";});
    });
    await test("U15",async()=>{
        await go("/pages/devices.html");
        const q=await db.query("SELECT id FROM device WHERE device_token IN ('QA-OFFLINE','QA-SENSOR')");
        await waitFor(async()=>await ev("document.querySelectorAll('#devices-tbody tr').length >= 2"));
        const rows=await ev("Array.from(document.querySelectorAll('#devices-tbody tr')).map(r=>Array.from(r.cells).map(c=>c.textContent.trim()))");
        const off=await db.query("SELECT id FROM device WHERE device_token='QA-OFFLINE'");
        const on=await db.query("SELECT id FROM device WHERE device_token='QA-SENSOR'");
        check(/OFFLINE|NGOẠI TUYẾN/.test(rows.find(r=>r[0]===String(off.rows[0].id))?.[8]||""),"Thiết bị offline hiển thị sai.");
        check(/ONLINE|TRỰC TUYẾN/.test(rows.find(r=>r[0]===String(on.rows[0].id))?.[8]||""),"Thiết bị online hiển thị sai.");
        return "Trạng thái online/offline trên giao diện khớp dữ liệu thử.";
    });
    await test("U16",async()=>{
        await loginAs(admin);await ev("localStorage.clear(); sessionStorage.clear(); true");await go("/login.html");
        await ensure('[data-language="en"]');await click('[data-language="en"]');
        check((await text("#login-heading")).includes("Welcome back"),"Tiêu đề đăng nhập EN sai.");
        await click('[data-language="vi"]');check((await text("#login-heading")).includes("Chào mừng trở lại"),"Tiêu đề đăng nhập VI sai.");
        await loginAs(admin);
        const pages=[
            ["/pages/warehouses.html",".page-title-group h2","Kho lạnh","Cold Storage Warehouses"],
            ["/pages/vehicles.html",".page-title-group h2","Xe vận chuyển","Delivery Vehicles"],
            ["/pages/alerts.html",".page-title-group h2","Cảnh báo và sự cố","Alerts & Incidents"],
            ["/pages/agri-batches.html",".batch-header h1","Lô nông sản từ Agri Audit","Agri-Audit Produce Batches"],
            ["/pages/user-approvals.html",".approval-header h2","Quản lý tài khoản","Account Management"],
            ["/pages/tracking.html","#tracking-heading","Lô hàng đang vận chuyển","Shipments in transit"]
        ];
        const errors=[];
        for(const [url,sel,vi,en] of pages){
            await go(url);await click('[data-language="en"]');await sleep(300);
            const english=await text(sel);await click('[data-language="vi"]');await sleep(300);
            const vietnamese=await text(sel);
            if(!english.toLocaleLowerCase().includes(en.toLocaleLowerCase())||!vietnamese.toLocaleLowerCase().includes(vi.toLocaleLowerCase()))errors.push(url+": EN="+english.trim().slice(0,70)+"; VI="+vietnamese.trim().slice(0,70));
        }
        check(!errors.length,"Nhãn chưa khớp: "+errors.join(" / "));
        return "Đã đổi VI/EN và đối chiếu tiêu đề ở đăng nhập, kho, xe, cảnh báo, lô hàng, tài khoản và theo dõi.";
    });
    await test("U17",async()=>{await loginAs(admin);await ev("localStorage.clear(); sessionStorage.clear(); true");await go("/login.html");await click('[data-language="en"]');await go("/login.html");check(await ev("document.documentElement.lang")==="en","Mất ngôn ngữ khi tải lại.");await click('[data-language="vi"]');return "Đã kiểm tra lưu ngôn ngữ khi tải lại; kích thước điện thoại được kiểm tra ở U18.";});
    await test("U18",async()=>{
        await loginAs(user);
        await send("Emulation.setDeviceMetricsOverride",{width:390,height:844,deviceScaleFactor:1,mobile:true});
        await go("/pages/tracking.html");check(await has("#tracking-search"),"Thiếu ô tìm trên màn hình nhỏ.");
        await send("Network.enable");await send("Network.emulateNetworkConditions",{offline:true,latency:0,downloadThroughput:0,uploadThroughput:0});
        try {await click("#tracking-refresh");await sleep(800);}
        finally {await send("Network.emulateNetworkConditions",{offline:false,latency:0,downloadThroughput:-1,uploadThroughput:-1});}
        await click("#tracking-refresh");await waitFor(async()=> (await text("#tracking-body")).includes("QA-UI-MOVING"));
        await send("Emulation.clearDeviceMetricsOverride");
        return "Đã thử chiều rộng 390 px và khôi phục tải dữ liệu sau mất mạng.";
    });
}
main().catch(e=>{console.error("Runner stopped:",String(e.message).replaceAll(password,"[redacted]").replaceAll(secret,"[redacted]"));process.exitCode=1;})
    .finally(async()=>{
        for(const id of [...Array.from({length:17},(_,i)=>"A"+String(i+1).padStart(2,"0")),...Array.from({length:13},(_,i)=>"B"+String(i+1).padStart(2,"0")),...Array.from({length:14},(_,i)=>"C"+String(i+1).padStart(2,"0")),...Array.from({length:15},(_,i)=>"D"+String(i+1).padStart(2,"0")),...Array.from({length:18},(_,i)=>"U"+String(i+1).padStart(2,"0"))]) {
            if(!results[id])blocked(id,"Ca chưa chạy do bước chuẩn bị hoặc ca phụ thuộc bị lỗi.");
        }
        fs.writeFileSync(path.join(__dirname,"local-qa-results.json"),JSON.stringify({date:new Date().toISOString(),environment:"PostgreSQL 17 local isolated; Chrome headless; Agri API mock",results},null,2));
        if(cdp)cdp.close();
        if(chrome)chrome.kill();
        if(app)app.kill();
        mock.close();await db.end();
        if(chromeDir){const resolved=path.resolve(chromeDir);if(path.dirname(resolved)===path.resolve(os.tmpdir())&&path.basename(resolved).startsWith("coldchain-chrome-")){try{fs.rmSync(resolved,{recursive:true,force:true,maxRetries:5,retryDelay:300});}catch{}}}
    });
