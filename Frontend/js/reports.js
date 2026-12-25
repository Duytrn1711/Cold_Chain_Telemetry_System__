/**
 * Cold Chain Reports & Compliance Analytics Controller
 * Manages GDP audits, excursion incident analysis, MKT calculations & document generation
 */

let summaryData = null;
let facilityAuditList = [];
let complianceTrendChart = null;
let rootCausePieChart = null;

document.addEventListener("DOMContentLoaded", async () => {
    initReportDates();
    document.getElementById("generate-report-form")?.addEventListener("submit", handleGenerateReportSubmit);
    document.getElementById("report-cancel")?.addEventListener("click", closeGenerateReportModal);
    await loadReportsData();
    initReportCharts();
});

/**
 * Initialize default dates in custom report modal
 */
function initReportDates() {
    const today = new Date().toISOString().slice(0, 10);
    const sevenDaysAgo = new Date(Date.now() - 7 * 86400000).toISOString().slice(0, 10);

    const startInput = document.getElementById("rep-start-date");
    const endInput = document.getElementById("rep-end-date");
    if (startInput) startInput.value = sevenDaysAgo;
    if (endInput) endInput.value = today;
}

/**
 * Load data for reports dashboard from database
 */
async function loadReportsData(period = null) {
    try {
        const periodSelect = document.getElementById("report-period-select");
        const currentPeriod = period !== null ? period : (periodSelect ? periodSelect.value : "all");
        
        const res = await api.get("/data/reports", { period: currentPeriod });

        if (res && res.success && res.data) {
            const reportData = res.data;
            facilityAuditList = reportData.facilityAuditList || [];
            updateExecutiveKPIs(reportData.overall);
            renderFacilityAuditTable();
            return;
        }
    } catch (err) {
        console.error("Could not load reports data from /data/reports:", err);
    }
}

/**
 * Update top KPI cards
 */
function updateExecutiveKPIs(overall) {
    if (!overall) return;

    const rateEl = document.getElementById("kpi-compliance-rate");
    if (rateEl) {
        rateEl.textContent = overall.complianceRate == null ? "—" : `${overall.complianceRate.toFixed(1)}%`;
    }

    const excEl = document.getElementById("kpi-excursions-total");
    if (excEl) {
        excEl.textContent = overall.totalExcursions !== undefined ? overall.totalExcursions : 0;
    }

    const mktEl = document.getElementById("kpi-mkt-value");
    if (mktEl) {
        mktEl.textContent = overall.avgTemp == null ? "—" : `${overall.avgTemp.toFixed(1)}°C`;
    }

    const auditCountEl = document.getElementById("kpi-audit-count");
    if (auditCountEl) {
        auditCountEl.textContent = overall.compliantAuditCount !== undefined ? overall.compliantAuditCount : 0;
    }
}

/**
 * Render facility performance comparison table
 */
function renderFacilityAuditTable() {
    const tbody = document.getElementById("facility-audit-tbody");
    if (!tbody) return;

    if (!facilityAuditList || facilityAuditList.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="10" style="text-align:center; padding:36px; color:#94a3b8;">
                    No cold chain telemetry records found in database for the selected period.
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = facilityAuditList.map(row => {
        const isCompliant = row.status === "COMPLIANT";
        const badgeClass = row.status === "NO DATA" ? "badge-neutral" : (isCompliant ? "badge-online" : "badge-critical");
        const rateColor = row.compliance == null ? "#64748b" : (row.compliance >= 98.0 ? "#10b981" : (row.compliance >= 95.0 ? "#f59e0b" : "#ef4444"));

        return `
            <tr>
                <td>
                    <div style="display:flex; align-items:center; gap:8px;">
                        <span>${row.isVehicle ? '🚚' : '🏢'}</span>
                        <strong style="color:#0f172a;">${row.name}</strong>
                    </div>
                </td>
                <td>
                    <span style="font-size:12px; color:#64748b;">${row.category}</span>
                </td>
                <td style="font-weight:600;">${row.sensors} Nodes</td>
                <td style="font-family:'JetBrains Mono',monospace; font-size:12px;">${row.readings.toLocaleString()}</td>
                <td>
                    <strong style="color:${rateColor}; font-size:13px; font-family:'JetBrains Mono',monospace;">
                        ${row.compliance == null ? "—" : `${row.compliance.toFixed(1)}%`}
                    </strong>
                </td>
                <td style="font-size:12px; font-family:'JetBrains Mono',monospace; color:#475569;">
                    ${row.minTemp == null ? "—" : `${row.minTemp.toFixed(1)}°C`} - <span style="color:${row.maxTemp > 8.0 ? '#ef4444' : '#475569'}; font-weight:${row.maxTemp > 8.0 ? '700' : '400'}">${row.maxTemp == null ? "—" : `${row.maxTemp.toFixed(1)}°C`}</span>
                </td>
                <td>
                    <span style="font-weight:700; color:${row.excursions > 0 ? '#ef4444' : '#10b981'};">
                        ${row.excursions}
                    </span>
                </td>
                <td style="font-family:'JetBrains Mono',monospace; font-size:12px;">
                    ${row.mkt == null ? "—" : `${row.mkt.toFixed(1)}°C`}
                </td>
                <td>
                    <span class="badge ${badgeClass}">${row.status}</span>
                </td>
                <td>
                    <div style="display:flex; gap:6px;">
                        <button type="button" class="btn-table-action" style="color:#2563eb; border-color:#bfdbfe;" onclick="downloadReportDoc('${row.name.replace(/\s+/g, '_')}_Audit', 'pdf')">
                            📄 PDF
                        </button>
                    </div>
                </td>
            </tr>
        `;
    }).join("");
}

/**
 * Period Selector Change
 */
async function changeReportPeriod() {
    const period = document.getElementById("report-period-select").value;
    showToast(`Loading database records for period: ${period}...`, "info");
    await loadReportsData(period);
}

/**
 * Export table to CSV
 */
function exportFacilityAuditReport() {
    if (!facilityAuditList || facilityAuditList.length === 0) {
        showToast("No compliance audit records found to export", "warning");
        return;
    }

    const headers = ["Entity Name", "Category", "Sensors", "Total Readings", "Compliant Readings", "Compliance Rate (%)", "Min Temp (C)", "Max Temp (C)", "Excursions", "MKT (C)", "Audit Status"];
    const rows = facilityAuditList.map(r => [
        `"${r.name}"`,
        `"${r.category}"`,
        r.sensors,
        r.readings,
        r.compliant_readings !== undefined ? r.compliant_readings : "",
        r.compliance == null ? "" : r.compliance.toFixed(1),
        r.minTemp == null ? "" : r.minTemp.toFixed(1),
        r.maxTemp == null ? "" : r.maxTemp.toFixed(1),
        r.excursions,
        r.mkt == null ? "" : r.mkt.toFixed(1),
        `"${r.status}"`
    ]);

    const csvContent = "data:text/csv;charset=utf-8," + [headers.join(","), ...rows.map(e => e.join(","))].join("\n");
    const link = document.createElement("a");
    link.setAttribute("href", encodeURI(csvContent));
    link.setAttribute("download", `coldchain_facility_audit_${new Date().toISOString().slice(0, 10)}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);

    showToast("✓ Facility audit report downloaded (CSV)", "success");
}

/**
 * Download standard report documents
 */
function downloadReportDoc(docName, format) {
    if (format === "pdf") {
        if (typeof window.generateAuditCertificate === "function") {
            window.generateAuditCertificate(docName.replace(/_/g, " "));
        } else {
            showToast(`Generating print-ready PDF: ${docName}...`, "info");
        }
    } else if (format === "xlsx" || format === "csv") {
        const item = facilityAuditList.find(r => r.name.replace(/\s+/g, '_') === docName.replace(/_Audit$/, "")) || facilityAuditList[0];
        const rows = [
            ["Cold Chain Telemetry Management System - Official Audit Record"],
            [`Entity: ${item ? item.name : docName}`, `Category: ${item ? item.category : ''}`, `Date: ${new Date().toISOString()}`],
            ["Configured Temperature Range: 2.0°C - 8.0°C"],
            [`Compliance Rate: ${item ? item.compliance == null ? "N/A" : item.compliance.toFixed(1) + '%' : 'N/A'}`, `Audit Status: ${item ? item.status : 'N/A'}`],
            [`Total Readings: ${item ? item.readings : 0}`, `Excursions: ${item ? item.excursions : 0}`, `Average: ${item && item.mkt != null ? item.mkt.toFixed(1) + '°C' : 'N/A'}`],
            [`Sensor Nodes: ${item ? item.sensors : 0}`, `Recorded Range: ${item && item.minTemp != null ? item.minTemp.toFixed(1) + '°C to ' + item.maxTemp.toFixed(1) + '°C' : 'N/A'}`]
        ];

        const csvContent = "data:text/csv;charset=utf-8," + rows.map(e => e.join(",")).join("\n");
        const link = document.createElement("a");
        link.setAttribute("href", encodeURI(csvContent));
        link.setAttribute("download", `${docName}_${new Date().toISOString().slice(0, 10)}.csv`);
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);

        showToast(`✓ Document downloaded: ${docName}.csv`, "success");
    }
}

/**
 * Modal helpers for custom report generation
 */
function openGenerateReportModal() {
    const modal = document.getElementById("generate-report-modal");
    if (!modal) return;
    const vi = window.getUiLanguage?.() !== "en";
    const labels = {
        "report-dialog-title": ["Tạo báo cáo mới", "Generate new report"],
        "report-type-label": ["Phạm vi", "Scope"],
        "report-start-label": ["Ngày bắt đầu", "Start date"],
        "report-end-label": ["Ngày kết thúc", "End date"],
        "report-format-label": ["Định dạng", "Format"],
        "report-cancel": ["Hủy", "Cancel"],
        "report-submit": ["Tạo báo cáo", "Generate report"]
    };
    Object.entries(labels).forEach(([id, values]) => {
        document.getElementById(id).textContent = values[vi ? 0 : 1];
    });
    const options = document.getElementById("rep-type-select").options;
    ["all", "warehouse", "vehicle"].forEach((value, index) => {
        options[index].textContent = (vi
            ? ["Tất cả kho và xe", "Kho lạnh", "Xe vận chuyển"]
            : ["All warehouses and vehicles", "Warehouses", "Vehicles"])[index];
    });
    document.getElementById("report-dialog-message").textContent = "";
    if (!modal.open) modal.showModal();
}

function closeGenerateReportModal() {
    const modal = document.getElementById("generate-report-modal");
    if (modal?.open) modal.close();
}

function reportEscape(value) {
    return String(value ?? "").replace(/[&<>"']/g, c => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
    })[c]);
}

function reportCsvCell(value) {
    if (typeof value === "number") return String(value);
    let text = String(value ?? "");
    // Prevent spreadsheet formulas in names and other text fields.
    if (/^\s*[=+\-@]/.test(text)) text = "'" + text;
    return '"' + text.replace(/"/g, '""') + '"';
}

function downloadReportFile(content, mime, filename) {
    const url = URL.createObjectURL(new Blob([content], { type: mime }));
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
}

async function handleGenerateReportSubmit(e) {
    e.preventDefault();
    const type = document.getElementById("rep-type-select").value;
    const start = document.getElementById("rep-start-date").value;
    const end = document.getElementById("rep-end-date").value;
    const format = document.getElementById("rep-export-format").value;
    const message = document.getElementById("report-dialog-message");
    const submit = document.getElementById("report-submit");
    const vi = window.getUiLanguage?.() !== "en";
    if (!start || !end || start > end) {
        message.textContent = vi ? "Khoảng ngày không hợp lệ." : "Invalid date range.";
        return;
    }
    // Open the print window during the user gesture to avoid popup blocking.
    const printWindow = format === "pdf" ? window.open("", "_blank") : null;
    if (format === "pdf" && !printWindow) {
        message.textContent = vi ? "Hãy cho phép cửa sổ bật lên để lưu PDF." : "Allow popups to save as PDF.";
        return;
    }
    submit.disabled = true;
    message.textContent = vi ? "Đang lấy dữ liệu..." : "Loading data...";
    try {
        const response = await api.get("/data/reports", { start, end });
        if (!response?.success || !response.data) throw new Error("Report data unavailable");
        const rows = (response.data.facilityAuditList || []).filter(row =>
            type === "all" || (type === "vehicle" ? row.isVehicle : !row.isVehicle));
        if (!rows.some(row => row.readings > 0)) {
            if (printWindow) printWindow.close();
            message.textContent = vi ? "Không có số đo trong khoảng ngày đã chọn." : "No readings for the selected dates.";
            return;
        }
        const headers = vi
            ? ["Kho / xe", "Số thiết bị", "Số đo", "Tuân thủ (%)", "Min (°C)", "Max (°C)", "Vượt ngưỡng", "Trạng thái"]
            : ["Warehouse / vehicle", "Sensors", "Readings", "Compliance (%)", "Min (°C)", "Max (°C)", "Excursions", "Status"];
        const status = value => vi ? ({ COMPLIANT: "Tuân thủ", "REVIEW REQUIRED": "Cần xem xét", "NO DATA": "Chưa có dữ liệu" })[value] || value : value;
        const data = rows.map(row => [row.name, row.sensors, row.readings, row.compliance,
            row.minTemp, row.maxTemp, row.excursions, status(row.status)]);
        const filename = "cold-chain-report_" + type + "_" + start + "_" + end;
        if (format === "csv") {
            const csv = [headers, ...data].map(row => row.map(reportCsvCell).join(",")).join("\r\n");
            downloadReportFile("\uFEFF" + csv, "text/csv;charset=utf-8", filename + ".csv");
        } else {
            const title = vi ? "Báo cáo vận hành chuỗi lạnh" : "Cold Chain operational report";
            const table = "<table><thead><tr>" + headers.map(h => "<th>" + reportEscape(h) + "</th>").join("") +
                "</tr></thead><tbody>" + data.map(row => "<tr>" + row.map(v => "<td>" + reportEscape(v ?? "—") + "</td>").join("") + "</tr>").join("") + "</tbody></table>";
            const html = '<!doctype html><html><head><meta charset="utf-8"><title>' + reportEscape(title) +
                '</title><style>body{font:14px Arial,sans-serif;color:#172b4d;margin:32px}table{border-collapse:collapse;width:100%}th,td{border:1px solid #cbd5e1;padding:8px;text-align:left}th{background:#e2e8f0}@media print{body{margin:12px}thead{display:table-header-group}tr{break-inside:avoid}}</style></head><body><h1>' +
                reportEscape(title) + "</h1><p>" + reportEscape(start + " – " + end) + "</p><p>" +
                (vi ? "Ngưỡng nhiệt độ 2–8°C. Dữ liệu số đo cảm biến trong PostgreSQL." : "Temperature range 2–8°C. Sensor readings from PostgreSQL.") +
                "</p>" + table + "</body></html>";
            if (format === "pdf") {
                printWindow.document.open();
                printWindow.document.write(html);
                printWindow.document.close();
                printWindow.focus();
                setTimeout(() => { if (!printWindow.closed) printWindow.print(); }, 250);
            } else {
                downloadReportFile(html, "text/html;charset=utf-8", filename + ".html");
            }
        }
        closeGenerateReportModal();
        showToast(vi ? "Đã tạo báo cáo." : "Report generated.", "success");
    } catch (error) {
        if (printWindow) printWindow.close();
        message.textContent = vi ? "Không thể tạo báo cáo. Kiểm tra kết nối và đăng nhập." : "Could not generate report. Check your connection and login.";
    } finally {
        submit.disabled = false;
    }
}

/**
 * Initialize Analytics Charts
 */
function initReportCharts() {
    initComplianceTrendChart();
    initRootCauseChart();
}

function initComplianceTrendChart() {
    const canvas = document.getElementById("complianceTrendChart");
    if (!canvas) return;
    complianceTrendChart = new Chart(canvas, {
        type: "bar",
        data: {
            labels: facilityAuditList.map(row => row.name),
            datasets: [
                { type: "bar", label: "Measured excursions", data: facilityAuditList.map(row => Number(row.excursions || 0)), backgroundColor: "rgba(239,68,68,0.65)" },
                { type: "line", label: "Measured compliance (%)", data: facilityAuditList.map(row => row.compliance), borderColor: "#10b981", spanGaps: false }
            ]
        },
        options: { responsive: true, maintainAspectRatio: false, scales: { y: { beginAtZero: true }, x: { grid: { display: false } } } }
    });
}

function initRootCauseChart() {
    const canvas = document.getElementById("rootCausePieChart");
    if (!canvas) return;
    api.get("/alerts").then(response => {
        const counts = {};
        (Array.isArray(response.data) ? response.data : []).forEach(alert => {
            const label = alert.alert_type || "Unclassified";
            counts[label] = (counts[label] || 0) + 1;
        });
        rootCausePieChart = new Chart(canvas, {
            type: "doughnut",
            data: { labels: Object.keys(counts), datasets: [{ data: Object.values(counts), backgroundColor: ["#f59e0b", "#ef4444", "#3b82f6", "#94a3b8"], borderWidth: 2, borderColor: "#ffffff" }] },
            options: { responsive: true, maintainAspectRatio: false, cutout: "65%", plugins: { legend: { display: true } } }
        });
    }).catch(error => console.error("Could not load alert categories:", error));
}
