const trackingSafe = (value) => String(value ?? "—").replace(/[&<>"']/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[char]));
const trackingCopy = {
    vi: {
        brand: "Cold Chain · Theo dõi lô hàng", badge: "Theo dõi vận chuyển", heading: "Lô hàng đang vận chuyển",
        description: "Tra cứu các lô đang được xử lý cùng trạng thái hiện tại, xe phụ trách và lộ trình.",
        refresh: "Làm mới", summary: "Đang vận chuyển", loading: "Đang tải lô hàng…",
        search: "Tìm theo mã lô, sản phẩm, biển số xe hoặc lộ trình…", searchLabel: "Tìm lô hàng",
        columns: ["MÃ LÔ / SẢN PHẨM", "SỐ LƯỢNG", "TRẠNG THÁI", "XE", "LỘ TRÌNH"],
        noMatch: "Không tìm thấy lô hàng phù hợp.", noBatches: "Hiện không có lô hàng nào đang được theo dõi.",
        loadError: "Không thể tải lô hàng đang vận chuyển. Vui lòng thử làm mới.", updated: (time) => `Cập nhật ${time}`,
        destinationPending: "Chưa có điểm đến", to: "Đến",
        statuses: {
            PICKUP_ASSIGNED: "Xe đang đến lấy hàng", PICKED_UP: "Đã lấy hàng · đang về kho",
            AT_INSPECTION: "Đã đến điểm kiểm định", DELIVERY_READY: "Đạt kiểm định · chờ giao",
            RETURN_READY: "Không đạt · chờ hoàn hàng", OUT_FOR_DELIVERY: "Đang giao đến điểm tiêu thụ",
            OUT_FOR_RETURN: "Đang hoàn hàng về nông dân"
        }
    },
    en: {
        brand: "Cold Chain · Shipment Tracking", badge: "Shipment tracking", heading: "Shipments in transit",
        description: "Find shipments being handled and view their current status, assigned vehicle, and route.",
        refresh: "Refresh", summary: "Currently in transit", loading: "Loading shipments…",
        search: "Search by batch code, product, vehicle plate, or route…", searchLabel: "Search shipments",
        columns: ["BATCH / PRODUCT", "QUANTITY", "STATUS", "VEHICLE", "ROUTE"],
        noMatch: "No shipments match your search.", noBatches: "There are no active shipments to track.",
        loadError: "Could not load shipments in transit. Please try again.", updated: (time) => `Updated ${time}`,
        destinationPending: "Destination pending", to: "To",
        statuses: {
            PICKUP_ASSIGNED: "Vehicle en route to farmer", PICKED_UP: "Picked up · returning to warehouse",
            AT_INSPECTION: "Arrived at inspection point", DELIVERY_READY: "Approved · awaiting delivery",
            RETURN_READY: "Rejected · awaiting return", OUT_FOR_DELIVERY: "Delivering to consumption point",
            OUT_FOR_RETURN: "Returning batch to farmer"
        }
    }
};
let trackingLoading = false;
let movingBatches = [];
let trackingUpdatedAt = null;

function trackingLanguage() {
    return (window.getUiLanguage?.() || localStorage.getItem("coldchain_ui_language") || "vi") === "en" ? "en" : "vi";
}

function applyTrackingLanguage() {
    const copy = trackingCopy[trackingLanguage()];
    const setText = (id, value) => { const element = document.getElementById(id); if (element) element.textContent = value; };
    setText("tracking-brand-title", copy.brand);
    setText("tracking-page-badge", copy.badge);
    setText("tracking-heading", copy.heading);
    setText("tracking-description", copy.description);
    setText("tracking-refresh", copy.refresh);
    setText("tracking-summary-label", copy.summary);
    ["tracking-col-batch", "tracking-col-quantity", "tracking-col-status", "tracking-col-vehicle", "tracking-col-route"]
        .forEach((id, index) => setText(id, copy.columns[index]));
    const search = document.getElementById("tracking-search");
    if (search) { search.placeholder = copy.search; search.setAttribute("aria-label", copy.searchLabel); }
    if (trackingLoading) setText("tracking-updated", copy.loading);
    else if (trackingUpdatedAt) {
        const time = trackingUpdatedAt.toLocaleTimeString(trackingLanguage() === "vi" ? "vi-VN" : "en-US");
        setText("tracking-updated", copy.updated(time));
    }
    renderMovingBatches();
}

function renderMovingBatches() {
    const body = document.getElementById("tracking-body");
    if (!body) return;
    const copy = trackingCopy[trackingLanguage()];
    const query = (document.getElementById("tracking-search")?.value || "").trim().toLocaleLowerCase();
    const filtered = movingBatches.filter((batch) => [
        batch.external_batch_code, batch.product_name, batch.product_type,
        batch.license_plate, batch.route_origin, batch.route_destination
    ].some((value) => String(value || "").toLocaleLowerCase().includes(query)));
    document.getElementById("tracking-count").textContent = query ? `${filtered.length} / ${movingBatches.length}` : movingBatches.length;
    if (!filtered.length) {
        body.innerHTML = `<tr><td class="tracking-message" colspan="5">${trackingSafe(query ? copy.noMatch : copy.noBatches)}</td></tr>`;
        return;
    }
    body.innerHTML = filtered.map((batch) => {
        const status = copy.statuses[batch.logistics_status] || batch.logistics_status || "—";
        return `<tr>
            <td><strong>${trackingSafe(batch.external_batch_code)}</strong><small>${trackingSafe(batch.product_name)}${batch.product_type ? ` · ${trackingSafe(batch.product_type)}` : ""}</small></td>
            <td>${trackingSafe(batch.quantity)} ${trackingSafe(batch.unit)}</td>
            <td><span class="tracking-status">${trackingSafe(status)}</span></td>
            <td><strong>${trackingSafe(batch.license_plate)}</strong></td>
            <td><div class="tracking-route"><span>${trackingSafe(batch.route_origin)}</span><span class="tracking-route-arrow" aria-label="${trackingSafe(copy.to)}">→</span><span>${trackingSafe(batch.route_destination || copy.destinationPending)}</span></div></td>
        </tr>`;
    }).join("");
}

async function loadMovingBatches() {
    if (trackingLoading) return;
    trackingLoading = true;
    const copy = trackingCopy[trackingLanguage()];
    const body = document.getElementById("tracking-body");
    document.getElementById("tracking-updated").textContent = copy.loading;
    try {
        const response = await api.get("/tracking");
        if (!response.success || !Array.isArray(response.data)) throw new Error("tracking request failed");
        movingBatches = response.data;
        trackingUpdatedAt = new Date();
        const time = trackingUpdatedAt.toLocaleTimeString(trackingLanguage() === "vi" ? "vi-VN" : "en-US");
        document.getElementById("tracking-updated").textContent = trackingCopy[trackingLanguage()].updated(time);
        renderMovingBatches();
    } catch (_) {
        body.innerHTML = `<tr><td class="tracking-message" colspan="5">${trackingSafe(trackingCopy[trackingLanguage()].loadError)}</td></tr>`;
    } finally {
        trackingLoading = false;
    }
}

document.addEventListener("DOMContentLoaded", () => {
    applyTrackingLanguage();
    document.getElementById("tracking-refresh")?.addEventListener("click", loadMovingBatches);
    document.getElementById("tracking-search")?.addEventListener("input", renderMovingBatches);
    window.addEventListener("coldchain:languagechange", applyTrackingLanguage);
    loadMovingBatches();
    window.setInterval(loadMovingBatches, 5000);
});
