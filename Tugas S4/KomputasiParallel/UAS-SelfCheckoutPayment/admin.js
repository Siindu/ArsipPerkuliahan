/**
 * Admin Dashboard Controller
 * IoT RFID Smart Retail Control Center
 * Handles real-time data sync, charts, topology, maintenance vitals, security alerts.
 */

// ─── Panel Navigation ─────────────────────────────────────────────────────────
const PANEL_TITLES = {
    overview: ['Overview', 'Real-time IoT monitoring dashboard'],
    transactions: ['Transactions', 'Full transaction history from kiosk sessions'],
    inventory: ['Inventory', 'Live RFID-tagged product stock levels'],
    security: ['Security', 'Gate breach alerts & RFID security monitoring'],
    maintenance: ['Maintenance', 'Edge gateway & Oracle Cloud infrastructure vitals']
};

function switchPanel(panelId, linkEl) {
    // Update active panel
    document.querySelectorAll('.admin-panel').forEach(p => p.classList.remove('active'));
    document.getElementById('panel-' + panelId).classList.add('active');

    // Update sidebar active state
    document.querySelectorAll('.menu-item').forEach(li => li.classList.remove('active'));
    if (linkEl) linkEl.closest('.menu-item').classList.add('active');
    else {
        const matchLi = document.querySelector(`.menu-item[data-panel="${panelId}"]`);
        if (matchLi) matchLi.classList.add('active');
    }

    // Update navbar title
    const [title, subtitle] = PANEL_TITLES[panelId] || ['Dashboard', ''];
    document.getElementById('panel-title').textContent = title;
    document.getElementById('panel-subtitle').textContent = subtitle;

    return false;
}

// ─── Clock ────────────────────────────────────────────────────────────────────
function updateAdminClock() {
    const now = new Date();
    const timeStr = now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: true });
    const clockEl = document.getElementById('sidebar-clock');
    if (clockEl) clockEl.textContent = timeStr;
}
setInterval(updateAdminClock, 1000);
updateAdminClock();

// ─── Toast Notification System ────────────────────────────────────────────────
function showToast(message, type = 'info', duration = 5000) {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');

    const colors = {
        info: { bg: '#0ea5e9', icon: 'info' },
        success: { bg: '#22c55e', icon: 'check-circle' },
        warning: { bg: '#f59e0b', icon: 'alert-triangle' },
        danger: { bg: '#ef4444', icon: 'shield-alert' }
    };
    const cfg = colors[type] || colors.info;

    toast.style.cssText = `
        background:${cfg.bg};color:white;
        padding:14px 20px;border-radius:14px;
        box-shadow:0 8px 24px rgba(0,0,0,0.12);
        display:flex;align-items:center;gap:12px;
        font-size:0.85rem;font-weight:600;font-family:var(--font-body);
        min-width:280px;max-width:380px;pointer-events:all;
        animation:slideInRight 0.3s ease-out forwards;
        cursor:pointer;
    `;
    toast.innerHTML = `
        <i data-lucide="${cfg.icon}" style="width:18px;height:18px;flex-shrink:0;"></i>
        <span style="flex:1;">${message}</span>
        <i data-lucide="x" style="width:14px;height:14px;flex-shrink:0;opacity:0.7;"></i>
    `;
    toast.addEventListener('click', () => toast.remove());
    container.appendChild(toast);
    lucide.createIcons();

    setTimeout(() => {
        if (toast.parentElement) {
            toast.style.animation = 'none';
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(40px)';
            toast.style.transition = 'all 0.3s ease';
            setTimeout(() => toast.remove(), 300);
        }
    }, duration);
}

// ─── Widget Rendering ─────────────────────────────────────────────────────────
let prevTxnCount = 0;
let prevAlertCount = 0;

function renderWidgets() {
    const stats = getDashboardStats();

    document.getElementById('w-inventory').textContent = stats.totalInventory.toLocaleString();
    document.getElementById('w-transactions').textContent = stats.transactionsToday;
    document.getElementById('w-revenue').textContent = formatRevenueShort(stats.revenueToday);
    document.getElementById('w-alerts').textContent = stats.securityAlerts;

    // Sidebar badges
    document.getElementById('sidebar-txn-count').textContent = stats.transactionsToday;
    document.getElementById('sidebar-alert-count').textContent = stats.securityAlerts;

    // Navbar alert badge
    const navBadge = document.getElementById('nav-alert-badge');
    if (stats.securityAlerts > 0) {
        navBadge.style.display = 'flex';
        navBadge.textContent = stats.securityAlerts;
    } else {
        navBadge.style.display = 'none';
    }

    // Security widget flash
    const alertCard = document.getElementById('widget-alerts-card');
    if (stats.securityAlerts > 0) {
        document.getElementById('w-alert-trend').className = 'widget-trend down';
        document.getElementById('w-alert-trend').innerHTML = `<i data-lucide="alert-triangle" style="width:10px;height:10px;"></i> <span>Active</span>`;
    } else {
        document.getElementById('w-alert-trend').className = 'widget-trend neutral';
        document.getElementById('w-alert-trend').innerHTML = `<i data-lucide="shield" style="width:10px;height:10px;"></i> <span>Monitoring</span>`;
    }

    // Toast if new transactions or alerts arrived
    if (stats.transactionsToday > prevTxnCount && prevTxnCount > 0) {
        showToast('New transaction completed at kiosk!', 'success');
    }
    if (stats.securityAlerts > prevAlertCount && prevAlertCount > 0) {
        showToast('⚠️ Security Alert: Unpaid RFID detected at gate!', 'danger', 7000);
        triggerAlertShake();
    }
    prevTxnCount = stats.transactionsToday;
    prevAlertCount = stats.securityAlerts;

    lucide.createIcons();
}

function formatRevenueShort(num) {
    if (num >= 1000000) return 'Rp ' + (num / 1000000).toFixed(1) + 'M';
    if (num >= 1000) return 'Rp ' + (num / 1000).toFixed(0) + 'K';
    return formatRupiah(num);
}

function triggerAlertShake() {
    const card = document.getElementById('widget-alerts-card');
    card.classList.add('shake-active');
    setTimeout(() => card.classList.remove('shake-active'), 600);
}

// ─── Transactions Table ────────────────────────────────────────────────────────
function renderTransactions() {
    const txns = getTransactions();

    // Overview table (top 5)
    const overviewTbody = document.getElementById('overview-txn-tbody');
    if (overviewTbody) {
        if (txns.length === 0) {
            overviewTbody.innerHTML = '<tr><td colspan="7" style="text-align:center;color:#94a3b8;padding:32px;">No transactions yet. Use the kiosk to simulate a purchase.</td></tr>';
        } else {
            overviewTbody.innerHTML = txns.slice(0, 5).map(t => buildTxnRow(t, false)).join('');
        }
    }

    // Full table
    const fullTbody = document.getElementById('full-txn-tbody');
    if (fullTbody) {
        if (txns.length === 0) {
            fullTbody.innerHTML = '<tr><td colspan="8" style="text-align:center;color:#94a3b8;padding:32px;">No transactions recorded yet.</td></tr>';
        } else {
            fullTbody.innerHTML = txns.map(t => buildTxnRow(t, true)).join('');
        }
    }

    const successBadge = document.getElementById('txn-success-badge');
    if (successBadge) {
        const successCount = txns.filter(t => t.status === 'Success').length;
        successBadge.textContent = `${successCount} Successful`;
    }

    lucide.createIcons();
}

function buildTxnRow(t, fullRow) {
    const statusBadge = t.status === 'Success'
        ? `<span class="badge badge-paid">${t.status}</span>`
        : `<span class="badge badge-unpaid">${t.status}</span>`;

    if (fullRow) {
        return `<tr>
            <td><span style="font-family:monospace;font-weight:600;color:var(--accent);">${t.id}</span></td>
            <td style="font-family:monospace;">${t.customerId}</td>
            <td style="font-weight:600;">${t.itemsCount} items</td>
            <td>${t.paymentMethod}</td>
            <td style="font-weight:700;font-family:var(--font-heading);">${formatRupiah(t.total)}</td>
            <td>${statusBadge}</td>
            <td>${formatDate(t.timestamp)}</td>
            <td style="font-family:monospace;">${formatTime(t.timestamp)}</td>
        </tr>`;
    } else {
        return `<tr>
            <td><span style="font-family:monospace;font-weight:600;color:var(--accent);">${t.id}</span></td>
            <td style="font-family:monospace;">${t.customerId}</td>
            <td>${t.itemsCount} items</td>
            <td>${t.paymentMethod}</td>
            <td style="font-weight:700;">${formatRupiah(t.total)}</td>
            <td>${statusBadge}</td>
            <td style="font-family:monospace;">${formatTime(t.timestamp)}</td>
        </tr>`;
    }
}

// ─── Inventory Table ───────────────────────────────────────────────────────────
function renderInventory() {
    const inventory = getInventory();
    const tbody = document.getElementById('inv-tbody');
    if (!tbody) return;

    tbody.innerHTML = inventory.map(item => {
        let stockClass = 'stock-high';
        let stockLabel = 'In Stock';
        if (item.baseStock <= 5) { stockClass = 'stock-critical'; stockLabel = 'Critical'; }
        else if (item.baseStock <= 15) { stockClass = 'stock-low'; stockLabel = 'Low Stock'; }

        const statusBadge = item.baseStock > 0
            ? `<span class="badge badge-paid">Active</span>`
            : `<span class="badge badge-unpaid">Out of Stock</span>`;

        return `<tr>
            <td><span style="font-family:monospace;font-weight:600;color:#64748b;">${item.id}</span></td>
            <td style="font-weight:700;">${item.name}</td>
            <td><span style="font-family:monospace;font-size:0.8rem;background:#f1f5f9;padding:2px 8px;border-radius:6px;">${item.rfid}</span></td>
            <td>${item.category}</td>
            <td style="font-weight:700;font-family:var(--font-heading);">${formatRupiah(item.price)}</td>
            <td>
                <div class="stock-indicator ${stockClass}">
                    <div class="stock-dot"></div>
                    <span>${item.baseStock} units — ${stockLabel}</span>
                </div>
            </td>
            <td>${statusBadge}</td>
        </tr>`;
    }).join('');

    const lastUpdated = document.getElementById('inv-last-updated');
    if (lastUpdated) {
        lastUpdated.textContent = 'Updated ' + new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: true });
    }

    lucide.createIcons();
}

// ─── Security Alerts ──────────────────────────────────────────────────────────
function renderAlerts() {
    const alerts = getAlerts();
    const list = document.getElementById('security-alerts-list');
    const badge = document.getElementById('security-count-badge');
    if (!list) return;

    if (badge) badge.textContent = `${alerts.length} Alert${alerts.length !== 1 ? 's' : ''}`;

    if (alerts.length === 0) {
        list.innerHTML = '<div style="text-align:center;color:#94a3b8;padding:32px;font-size:0.85rem;">No security alerts recorded.</div>';
        return;
    }

    list.innerHTML = alerts.map(a => {
        const isCritical = a.severity === 'critical';
        return `<div class="alert-item ${isCritical ? 'critical' : 'warning'}" style="animation:slideIn 0.2s ease-out;">
            <div class="alert-item-icon">
                <i data-lucide="${isCritical ? 'shield-x' : 'alert-triangle'}" style="width:18px;height:18px;"></i>
            </div>
            <div class="alert-item-content">
                <div class="alert-item-text">${a.message}</div>
                <div class="alert-item-time">${formatDate(a.timestamp)} · ${formatTime(a.timestamp)}</div>
            </div>
        </div>`;
    }).join('');

    lucide.createIcons();
}

// ─── Charts (Chart.js 4) ───────────────────────────────────────────────────────
let chartRevenue = null;
let chartTxnHour = null;
let chartInvCat = null;
let chartIncidents = null;

const CHART_DEFAULTS = {
    font: { family: 'Inter, sans-serif', size: 11 },
    gridColor: '#f1f5f9',
    tickColor: '#94a3b8',
};

function initCharts() {
    Chart.defaults.font.family = CHART_DEFAULTS.font.family;
    Chart.defaults.font.size = CHART_DEFAULTS.font.size;
    Chart.defaults.color = CHART_DEFAULTS.tickColor;

    // ── Chart 1: Revenue Trend (Line with gradient) ──
    const ctxRev = document.getElementById('chart-revenue').getContext('2d');
    const revGradient = ctxRev.createLinearGradient(0, 0, 0, 220);
    revGradient.addColorStop(0, 'rgba(14, 165, 233, 0.25)');
    revGradient.addColorStop(1, 'rgba(14, 165, 233, 0.0)');

    chartRevenue = new Chart(ctxRev, {
        type: 'line',
        data: {
            labels: ['9AM','10AM','11AM','12PM','1PM','2PM','3PM','4PM','5PM'],
            datasets: [{
                label: 'Revenue (Rp)',
                data: [0,0,0,0,0,0,0,0,0],
                borderColor: '#0ea5e9',
                backgroundColor: revGradient,
                borderWidth: 2.5,
                pointRadius: 4,
                pointBackgroundColor: '#fff',
                pointBorderColor: '#0ea5e9',
                pointBorderWidth: 2,
                fill: true,
                tension: 0.45
            }]
        },
        options: {
            responsive: true, maintainAspectRatio: false,
            animation: { duration: 800, easing: 'easeInOutQuart' },
            plugins: { legend: { display: false }, tooltip: { callbacks: { label: ctx => 'Rp ' + ctx.raw.toLocaleString('id-ID') } } },
            scales: {
                x: { grid: { color: CHART_DEFAULTS.gridColor }, border: { display: false } },
                y: { grid: { color: CHART_DEFAULTS.gridColor }, border: { display: false }, ticks: { callback: v => 'Rp' + (v/1000) + 'K' }, beginAtZero: true }
            }
        }
    });

    // ── Chart 2: Transactions per Hour (Bar, rounded) ──
    const ctxTxn = document.getElementById('chart-txn-hour').getContext('2d');
    chartTxnHour = new Chart(ctxTxn, {
        type: 'bar',
        data: {
            labels: ['9AM','10AM','11AM','12PM','1PM','2PM','3PM','4PM','5PM'],
            datasets: [{
                label: 'Transactions',
                data: [0,0,0,0,0,0,0,0,0],
                backgroundColor: 'rgba(34, 197, 94, 0.15)',
                borderColor: '#22c55e',
                borderWidth: 2,
                borderRadius: 8,
                borderSkipped: false,
            }]
        },
        options: {
            responsive: true, maintainAspectRatio: false,
            animation: { duration: 800, easing: 'easeInOutQuart' },
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { display: false }, border: { display: false } },
                y: { grid: { color: CHART_DEFAULTS.gridColor }, border: { display: false }, beginAtZero: true, ticks: { stepSize: 1 } }
            }
        }
    });

    // ── Chart 3: Inventory by Category (Doughnut) ──
    const ctxInv = document.getElementById('chart-inventory-cat').getContext('2d');
    chartInvCat = new Chart(ctxInv, {
        type: 'doughnut',
        data: {
            labels: ['Shoes', 'Clothing', 'Bags', 'Accessories'],
            datasets: [{
                data: [0,0,0,0],
                backgroundColor: ['rgba(14,165,233,0.8)','rgba(34,197,94,0.8)','rgba(245,158,11,0.8)','rgba(139,92,246,0.8)'],
                borderColor: '#ffffff',
                borderWidth: 3,
                hoverOffset: 8
            }]
        },
        options: {
            responsive: true, maintainAspectRatio: false,
            cutout: '68%',
            animation: { animateRotate: true, duration: 900 },
            plugins: { legend: { position: 'bottom', labels: { usePointStyle: true, pointStyle: 'circle', padding: 16 } } }
        }
    });

    // ── Chart 4: Security Incidents (Bar) ──
    const ctxInc = document.getElementById('chart-incidents').getContext('2d');
    chartIncidents = new Chart(ctxInc, {
        type: 'bar',
        data: {
            labels: ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'],
            datasets: [{
                label: 'Incidents',
                data: [0,0,0,0,0,0,0],
                backgroundColor: 'rgba(239, 68, 68, 0.15)',
                borderColor: '#ef4444',
                borderWidth: 2,
                borderRadius: 8,
                borderSkipped: false,
            }]
        },
        options: {
            responsive: true, maintainAspectRatio: false,
            animation: { duration: 800 },
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { display: false }, border: { display: false } },
                y: { grid: { color: CHART_DEFAULTS.gridColor }, border: { display: false }, beginAtZero: true, ticks: { stepSize: 1 } }
            }
        }
    });
}

function updateCharts() {
    const txns = getTransactions();
    const inventory = getInventory();
    const alerts = getAlerts();

    // Revenue Trend (accumulate per hour slot)
    const hourRevenue = new Array(9).fill(0);
    const hourTxns = new Array(9).fill(0);
    txns.forEach(t => {
        const h = new Date(t.timestamp).getHours();
        const idx = h - 9;
        if (idx >= 0 && idx < 9) {
            hourRevenue[idx] += t.total;
            hourTxns[idx] += 1;
        }
    });

    if (chartRevenue) {
        chartRevenue.data.datasets[0].data = hourRevenue;
        chartRevenue.update('none');
    }
    if (chartTxnHour) {
        chartTxnHour.data.datasets[0].data = hourTxns;
        chartTxnHour.update('none');
    }

    // Inventory by Category
    const catMap = {};
    inventory.forEach(item => {
        catMap[item.category] = (catMap[item.category] || 0) + item.baseStock;
    });
    if (chartInvCat) {
        chartInvCat.data.labels = Object.keys(catMap);
        chartInvCat.data.datasets[0].data = Object.values(catMap);
        chartInvCat.update('none');
    }

    // Security incidents (by day of week, current week)
    const dayAlerts = new Array(7).fill(0);
    alerts.forEach(a => {
        const d = new Date(a.timestamp).getDay();
        dayAlerts[d] += 1;
    });
    if (chartIncidents) {
        // Rotate: Mon=0..Sun=6
        const rotated = [dayAlerts[1],dayAlerts[2],dayAlerts[3],dayAlerts[4],dayAlerts[5],dayAlerts[6],dayAlerts[0]];
        chartIncidents.data.datasets[0].data = rotated;
        chartIncidents.update('none');
    }
}

// ─── IoT Topology Node Pings ─────────────────────────────────────────────────
const NODE_LATENCIES = {
    reader: { base: 4, range: 3, el: 'topo-reader-ping' },
    gate: { base: 6, range: 4, el: 'topo-gate-ping' },
    raspi: { base: 8, range: 5, el: 'topo-raspi-ping' },
    oci: { base: 28, range: 12, el: 'topo-oci-ping' },
    mysql: { base: 32, range: 10, el: 'topo-mysql-ping' }
};

function updateTopologyPings() {
    Object.values(NODE_LATENCIES).forEach(node => {
        const el = document.getElementById(node.el);
        if (el) {
            const ping = node.base + Math.floor(Math.random() * node.range);
            el.textContent = `${ping} ms ping`;
        }
    });
}

// ─── Maintenance Panel ────────────────────────────────────────────────────────
let uptimeSeconds = 0;
let raspiCpuBase = 18;
let ociLatencyBase = 32;

function updateMaintenanceVitals() {
    uptimeSeconds += 5;

    const cpu = raspiCpuBase + Math.floor(Math.random() * 10 - 4);
    const latency = ociLatencyBase + Math.floor(Math.random() * 12 - 5);
    const packetLoss = Math.random() < 0.05 ? (Math.random() * 0.3).toFixed(2) : '0.00';

    const h = Math.floor(uptimeSeconds / 3600);
    const m = Math.floor((uptimeSeconds % 3600) / 60);
    const s = uptimeSeconds % 60;
    const uptime = `${String(h).padStart(2,'0')}:${String(m).padStart(2,'0')}:${String(s).padStart(2,'0')}`;

    const cpuEl = document.getElementById('maint-cpu');
    const latencyEl = document.getElementById('maint-latency');
    const plEl = document.getElementById('maint-packet-loss');
    const uptimeEl = document.getElementById('maint-uptime');

    if (cpuEl) cpuEl.textContent = Math.max(5, cpu) + '%';
    if (latencyEl) latencyEl.textContent = Math.max(20, latency) + 'ms';
    if (plEl) plEl.textContent = packetLoss + '%';
    if (uptimeEl) uptimeEl.textContent = uptime;

    // Color coding
    if (cpuEl) cpuEl.style.color = cpu > 70 ? '#ef4444' : cpu > 40 ? '#f59e0b' : '#22c55e';
    if (latencyEl) latencyEl.style.color = latency > 80 ? '#ef4444' : latency > 50 ? '#f59e0b' : '#0ea5e9';
}

function renderNetworkStatus() {
    const nodes = [
        { name: 'RFID Checkout Reader', type: 'reader', online: true, ip: '192.168.1.101', icon: 'radar' },
        { name: 'RFID Security Gate', type: 'gate', online: true, ip: '192.168.1.102', icon: 'door-closed' },
        { name: 'Raspberry Pi Gateway', type: 'raspi', online: true, ip: '192.168.1.100', icon: 'circuit-board' },
        { name: 'Oracle Cloud VM', type: 'oci', online: true, ip: '129.146.xxx.xxx', icon: 'cloud' },
        { name: 'MySQL Database', type: 'mysql', online: true, ip: '10.0.0.2 (private)', icon: 'database' },
    ];

    const container = document.getElementById('network-status-list');
    if (!container) return;

    container.innerHTML = nodes.map(n => `
        <div class="network-item ${n.online ? 'online' : 'offline'}">
            <div class="network-details">
                <div class="network-icon">
                    <i data-lucide="${n.icon}" style="width:18px;height:18px;"></i>
                </div>
                <div>
                    <div class="network-name">${n.name}</div>
                    <div class="network-meta">${n.ip}</div>
                </div>
            </div>
            <div class="network-status">
                <div class="indicator-dot ${n.online ? 'indicator-online' : 'indicator-offline'}"></div>
                <div class="network-ping" id="net-ping-${n.type}">— ms</div>
            </div>
        </div>
    `).join('');

    lucide.createIcons();
}

function updateNetworkPings() {
    const pings = {
        reader: [3, 7], gate: [5, 10], raspi: [7, 14], oci: [25, 45], mysql: [28, 50]
    };
    Object.entries(pings).forEach(([key, [min, max]]) => {
        const el = document.getElementById('net-ping-' + key);
        if (el) el.textContent = (min + Math.floor(Math.random() * (max - min))) + ' ms';
    });
}

// ─── Maintenance Event Log ─────────────────────────────────────────────────────
const MAINT_LOG_EVENTS = [
    { icon: 'check-circle', color: '#22c55e', msg: 'System boot complete — all nodes online' },
    { icon: 'database', color: '#0ea5e9', msg: 'MySQL: Established connection to Oracle Cloud VM' },
    { icon: 'shield', color: '#22c55e', msg: 'RFID Gate firmware v2.1.4 — verified' },
    { icon: 'cpu', color: '#f59e0b', msg: 'Raspberry Pi CPU throttle: 78°C — fan active' },
    { icon: 'cloud', color: '#0ea5e9', msg: 'Oracle Cloud heartbeat: 200 OK (32ms)' },
    { icon: 'activity', color: '#22c55e', msg: 'RFID reader antenna calibrated — Ready' },
];

function populateMaintLog() {
    const container = document.getElementById('maint-log-list');
    if (!container) return;

    const now = new Date();
    container.innerHTML = MAINT_LOG_EVENTS.map((e, i) => {
        const t = new Date(now.getTime() - (MAINT_LOG_EVENTS.length - i) * 60000 * 3);
        return `<div style="display:flex;gap:10px;align-items:flex-start;padding:8px 0;border-bottom:1px solid var(--border-color);">
            <i data-lucide="${e.icon}" style="width:14px;height:14px;color:${e.color};flex-shrink:0;margin-top:2px;"></i>
            <div>
                <div style="font-size:0.8rem;font-weight:600;color:var(--primary);">${e.msg}</div>
                <div style="font-size:0.7rem;color:#64748b;">${t.toLocaleTimeString('en-US',{hour:'2-digit',minute:'2-digit',hour12:true})}</div>
            </div>
        </div>`;
    }).join('');
    lucide.createIcons();
}

// ─── Security Breach Simulation ───────────────────────────────────────────────
document.getElementById('btn-simulate-breach').addEventListener('click', () => {
    addAlert('CRITICAL: Unpaid RFID Tag detected at Security Gate 2 — Item: Nike Air Max', 'critical');
    renderAlerts();
    renderWidgets();
    updateCharts();
    showToast('⚠️ BREACH DETECTED: Unpaid item at Gate 2!', 'danger', 8000);

    // Flash admin background
    const body = document.getElementById('admin-body');
    body.classList.add('alarm-flash-active');
    setTimeout(() => body.classList.remove('alarm-flash-active'), 3000);

    triggerAlertShake();
});

document.getElementById('btn-clear-alerts').addEventListener('click', () => {
    localStorage.setItem('rfid_alerts', JSON.stringify([]));
    notifyStorageChange();
    renderAlerts();
    renderWidgets();
    updateCharts();
    showToast('All security alerts cleared.', 'info');
});

document.getElementById('btn-admin-gate-sim').addEventListener('click', () => {
    addAlert('TEST: Admin gate simulation triggered — Gate 1 test passed.', 'warning');
    renderAlerts();
    renderWidgets();
    showToast('Gate simulation completed — No breach detected.', 'success');
});

// ─── Database Reset ───────────────────────────────────────────────────────────
document.getElementById('btn-reset-db').addEventListener('click', () => {
    if (confirm('Reset all simulation data? This will clear transactions, alerts, and restore default inventory.')) {
        resetDatabaseToDefault();
        prevTxnCount = 0;
        prevAlertCount = 0;
        renderWidgets();
        renderTransactions();
        renderInventory();
        renderAlerts();
        updateCharts();
        showToast('Database reset to default state.', 'success');
    }
});

// ─── Real-Time Sync (localStorage events) ────────────────────────────────────
function handleDatabaseUpdate() {
    renderWidgets();
    renderTransactions();
    renderInventory();
    renderAlerts();
    updateCharts();
}

window.addEventListener('storage', handleDatabaseUpdate);
window.addEventListener('local-database-updated', handleDatabaseUpdate);

// ─── Bootstrap ────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    lucide.createIcons();

    // Initial render
    renderWidgets();
    renderTransactions();
    renderInventory();
    renderAlerts();
    initCharts();
    updateCharts();
    renderNetworkStatus();
    updateNetworkPings();
    updateTopologyPings();
    populateMaintLog();
    updateMaintenanceVitals();

    // Live update intervals
    setInterval(updateTopologyPings, 4000);
    setInterval(updateNetworkPings, 4000);
    setInterval(updateMaintenanceVitals, 5000);
});
