const API_BASE = 'http://localhost:8000';
const WS_URL = 'ws://localhost:8000/ws/dashboard';

let zones = {};
let incidents = [];
let currentUser = { id: 1, role: 'ADMIN' };
let ws = null;
let uptimeSeconds = 0;
let uptimeInterval = null;

// DOM REFS
const zoneGrid = document.getElementById('zoneGrid');
const priorityQueue = document.getElementById('priorityQueue');
const incidentLog = document.getElementById('incidentLog');
const wsStatus = document.getElementById('wsStatus');
const roleSelect = document.getElementById('roleSelect');
const userIdDisplay = document.getElementById('userIdDisplay');
const totalZonesEl = document.getElementById('totalZones');
const criticalCountEl = document.getElementById('criticalCount');
const incidentCountEl = document.getElementById('incidentCount');
const uptimeDisplay = document.getElementById('uptimeDisplay');

// HELPERS
function getStatusClass(state) {
    const s = state?.toUpperCase() || 'OFFLINE';
    if (s === 'SAFE') return 'status-safe';
    if (s === 'WARNING') return 'status-warning';
    if (s === 'CRITICAL') return 'status-critical';
    return 'status-offline';
}
function getLedClass(state) {
    const s = state?.toUpperCase() || 'OFFLINE';
    if (s === 'SAFE') return 'led-safe';
    if (s === 'WARNING') return 'led-warning';
    if (s === 'CRITICAL') return 'led-critical';
    return 'led-offline';
}
function getCardStateClass(state) {
    const s = state?.toUpperCase() || 'OFFLINE';
    if (s === 'SAFE') return 'state-safe';
    if (s === 'WARNING') return 'state-warning';
    if (s === 'CRITICAL') return 'state-critical';
    return 'state-offline';
}
function formatTime(d) {
    if (!d) return 'Never';
    return new Date(d).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
}
function formatDate(d) {
    if (!d) return '';
    return new Date(d).toLocaleDateString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
}

// RENDER ZONES
function renderZones() {
    const zoneList = Object.values(zones);
    if (zoneList.length === 0) {
        zoneGrid.innerHTML = `<div class="empty-state" style="grid-column:1/-1;"><i class="fas fa-plug"></i><p>No zones connected.</p></div>`;
        return;
    }
    let html = '';
    zoneList.forEach(z => {
        const state = z.state || 'OFFLINE';
        const risk = z.risk_score || 0;
        const fire = z.fire ?? 0;
        const gas = z.gas ?? 0;
        const water = z.water ?? 0;
        const pir = z.pir ?? 0;
        html += `
            <div class="zone-card ${getCardStateClass(state)}">
                <div class="zone-name">
                    <span class="zone-led ${getLedClass(state)}"></span> ${z.name}
                </div>
                <div class="zone-risk">${risk.toFixed(1)}<small>pts</small></div>
                <div class="zone-status-badge ${getStatusClass(state)}">${state}</div>
                <div class="zone-sensors">
                    <span class="sensor-fire">🔥 ${fire}</span>
                    <span class="sensor-gas">💨 ${gas}</span>
                    <span class="sensor-water">💧 ${water}</span>
                    <span class="sensor-pir">👤 ${pir}</span>
                </div>
                <div class="zone-heartbeat"><i class="fas fa-heartbeat"></i> ${formatTime(z.last_heartbeat)}</div>
            </div>
        `;
    });
    zoneGrid.innerHTML = html;
}

// RENDER PRIORITY
function renderPriority() {
    const criticalZones = Object.values(zones).filter(z => z.state === 'CRITICAL').sort((a,b) => (b.risk_score||0) - (a.risk_score||0));
    if (criticalZones.length === 0) {
        priorityQueue.innerHTML = `<div class="empty-state"><i class="fas fa-check-circle"></i><p>All clear. No critical zones.</p></div>`;
        return;
    }
    let html = '';
    criticalZones.forEach((z, idx) => {
        const rank = idx + 1;
        const medal = rank === 1 ? '🥇' : rank === 2 ? '🥈' : '🥉';
        let justification = `Score: ${z.risk_score?.toFixed(1)}`;
        if (z.risk_score > 80) justification += ' (Extreme Hazard)';
        else if (z.risk_score > 65) justification += ' (High Hazard)';
        const openInc = incidents.find(inc => inc.zone === z.name && (inc.status === 'OPEN' || inc.status === 'ACKNOWLEDGED'));
        const isAcked = openInc && openInc.status === 'ACKNOWLEDGED';
        html += `
            <div class="priority-item">
                <div style="display:flex; align-items:center; flex:1; gap:8px; flex-wrap:wrap;">
                    <span class="priority-rank">${medal}</span>
                    <div class="priority-info">
                        <div><strong>${z.name}</strong> <span class="priority-score">${z.risk_score?.toFixed(1)}</span></div>
                        <div class="priority-justify">${justification}</div>
                    </div>
                </div>
                <div>
                    ${openInc ? `<button class="btn-ack" ${isAcked ? 'disabled' : ''} data-incident-id="${openInc.id}" onclick="window.acknowledgeIncident(${openInc.id}, this)">${isAcked ? '✅ Acknowledged' : 'Acknowledge'}</button>` : '<span style="color:#5a6e87;font-size:12px;">No active incident</span>'}
                </div>
            </div>
        `;
    });
    priorityQueue.innerHTML = html;
    updateKPI();
}

function renderIncidents() {
    if (incidents.length === 0) {
        incidentLog.innerHTML = `<div class="empty-state" style="padding:20px;"><i class="fas fa-calendar-alt"></i><p>No incidents recorded.</p></div>`;
        return;
    }
    const sorted = [...incidents].sort((a,b) => new Date(b.started) - new Date(a.started)).slice(0, 15);
    let html = '';
    sorted.forEach(inc => {
        const icon = inc.status === 'RESOLVED' ? '✅' : inc.status === 'ACKNOWLEDGED' ? '👀' : '🚨';
        html += `
            <div class="log-item">
                <span><span class="log-zone">${inc.zone}</span> ${icon} ${inc.hazard || 'Multi'} <span style="color:#8c9db5;font-size:12px;">(${inc.status})</span></span>
                <span class="log-time">${formatDate(inc.started)}</span>
            </div>
        `;
    });
    incidentLog.innerHTML = html;
}

function updateKPI() {
    const zoneList = Object.values(zones);
    const critical = zoneList.filter(z => z.state === 'CRITICAL').length;
    const openIncidents = incidents.filter(i => i.status === 'OPEN' || i.status === 'ACKNOWLEDGED').length;
    totalZonesEl.textContent = zoneList.length;
    criticalCountEl.textContent = critical;
    incidentCountEl.textContent = openIncidents;
    document.getElementById('priorityBadge').textContent = `${critical} Critical`;
}
function updateUI() { renderZones(); renderPriority(); renderIncidents(); updateKPI(); }

// FETCH DATA
async function fetchZones() {
    try {
        const res = await fetch(`${API_BASE}/api/v1/zones/status`);
        if (res.ok) {
            const data = await res.json();
            const newZones = {};
            data.forEach(z => { newZones[z.id] = z; });
            zones = newZones;
            renderZones();
            updateKPI();
        }
    } catch(e) { console.warn('Fetch zones failed', e); }
}
async function fetchIncidents() {
    try {
        const res = await fetch(`${API_BASE}/api/v1/incidents`);
        if (res.ok) {
            incidents = await res.json();
            renderIncidents();
            updateKPI();
        }
    } catch(e) { console.warn('Fetch incidents failed', e); }
}
async function fetchInitialData() {
    await fetchZones();
    await fetchIncidents();
    renderPriority();
}

// WEBSOCKET
function connectWS() {
    wsStatus.innerHTML = `<i class="fas fa-circle" style="color:#ffb800;"></i> Connecting...`;
    try { ws = new WebSocket(WS_URL); } catch(e) { setTimeout(connectWS, 3000); return; }
    ws.onopen = () => { wsStatus.innerHTML = `<i class="fas fa-circle" style="color:#00e69c;"></i> Live`; };
    ws.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            if (data.event === 'STATE_UPDATE' && data.zone_id) {
                if (zones[data.zone_id]) {
                    zones[data.zone_id].state = data.state;
                    zones[data.zone_id].risk_score = data.risk_score;
                    zones[data.zone_id].last_heartbeat = new Date().toISOString();
                } else { fetchInitialData(); return; }
                updateUI();
            } else if (data.event === 'NEW_INCIDENT') {
                showToast(`🚨 CRITICAL ALERT`, `${data.zone} just became CRITICAL!`, 'critical');
                fetchIncidents();
            } else if (data.event === 'INCIDENT_RESOLVED') {
                showToast(`✅ Resolved`, `${data.zone} returned to SAFE.`, 'success');
                fetchIncidents();
            } else if (data.event === 'ACKNOWLEDGED') {
                showToast(`✅ Acknowledged`, `Incident #${data.incident_id} acknowledged.`, 'success');
                fetchIncidents();
            } else if (data.event === 'ADMIN_OVERRIDE') {
                showToast(`⚡ Admin Override`, `${data.zone} set to ${data.state} by ${data.admin}`, 'warning');
                fetchInitialData();
            } else if (data.event === 'STARTUP_RECOVERY') {
                showToast(`🔄 System Recovered`, `${data.zone} was CRITICAL during restart.`, 'warning');
                fetchInitialData();
            }
        } catch(e) { console.warn('WS parse error', e); }
    };
    ws.onclose = () => {
        wsStatus.innerHTML = `<i class="fas fa-circle" style="color:#ff3b5c;"></i> Disconnected`;
        setTimeout(connectWS, 2000);
    };
}

// ACKNOWLEDGE
async function acknowledgeIncident(incidentId, button) {
    if (!button) return;
    const role = currentUser.role;
    button.textContent = '⏳ ...';
    button.disabled = true;
    try {
        const res = await fetch(`${API_BASE}/api/v1/incidents/${incidentId}/acknowledge`, {
            method: 'POST',
            headers: { 'X-User-Id': currentUser.id, 'X-User-Role': role }
        });
        if (res.ok) {
            showToast('✅ Acknowledged', 'Incident acknowledged successfully.', 'success');
            const inc = incidents.find(i => i.id === incidentId);
            if (inc) inc.status = 'ACKNOWLEDGED';
            fetchIncidents(); renderPriority();
        } else if (res.status === 409) {
            showToast('⚠️ Conflict', 'Already acknowledged by another staff.', 'warning');
            button.textContent = '✅ Acknowledged'; button.disabled = true;
        } else if (res.status === 403) {
            showToast('⛔ Access Denied', 'Admin role required.', 'critical');
            button.textContent = '❌ Denied'; button.disabled = true;
            setTimeout(() => { button.textContent = 'Acknowledge'; button.disabled = false; }, 2000);
        } else {
            showToast('❌ Error', 'Failed to acknowledge.', 'critical');
            button.textContent = 'Acknowledge'; button.disabled = false;
        }
    } catch(e) {
        showToast('❌ Error', 'Network error.', 'critical');
        button.textContent = 'Acknowledge'; button.disabled = false;
    }
}
window.acknowledgeIncident = acknowledgeIncident;

// TOAST
function showToast(title, msg, type = 'info') {
    const container = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `<div class="toast-title">${title}</div><div class="toast-msg">${msg}</div>`;
    container.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(40px)';
        toast.style.transition = 'all 0.3s ease';
        setTimeout(() => toast.remove(), 400);
    }, 5000);
}

// UPTIME
function startUptime() {
    uptimeInterval = setInterval(() => {
        uptimeSeconds++;
        const hrs = String(Math.floor(uptimeSeconds / 3600)).padStart(2, '0');
        const mins = String(Math.floor((uptimeSeconds % 3600) / 60)).padStart(2, '0');
        const secs = String(uptimeSeconds % 60).padStart(2, '0');
        uptimeDisplay.textContent = `${hrs}:${mins}:${secs}`;
    }, 1000);
}

// ================================================
// 🔥 ADMIN FUNCTIONS
// ================================================
async function loadUsers() {
    try {
        const res = await fetch(`${API_BASE}/api/admin/users`, {
            headers: { 'X-User-Id': currentUser.id, 'X-User-Role': currentUser.role }
        });
        if (res.ok) {
            const users = await res.json();
            const container = document.getElementById('userList');
            container.innerHTML = users.map(u => 
                `<div style="display:flex; justify-content:space-between; padding:4px 0; border-bottom:1px solid #1e2835;">
                    <span>${u.username} (${u.role})</span>
                    ${u.id !== currentUser.id ? `<button onclick="deleteUser(${u.id})" style="background:transparent; border:none; color:#ff3b5c; cursor:pointer;">❌</button>` : ''}
                </div>`
            ).join('');
        }
    } catch(e) { console.warn('Load users failed', e); }
}
async function createUser() {
    const username = document.getElementById('newUsername').value;
    const password = document.getElementById('newPassword').value;
    const role = document.getElementById('newRole').value;
    if (!username || !password) return alert('Fill all fields');
    try {
        const res = await fetch(`${API_BASE}/api/admin/users`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', 'X-User-Id': currentUser.id, 'X-User-Role': currentUser.role },
            body: JSON.stringify({ username, password_hash: password, role })
        });
        if (res.ok) {
            showToast('✅ User Created', `User ${username} added.`, 'success');
            loadUsers();
            document.getElementById('newUsername').value = '';
            document.getElementById('newPassword').value = '';
        } else {
            const err = await res.json();
            showToast('❌ Error', err.detail || 'Failed', 'critical');
        }
    } catch(e) { console.warn(e); }
}
async function deleteUser(userId) {
    if (!confirm('Delete this user?')) return;
    try {
        const res = await fetch(`${API_BASE}/api/admin/users/${userId}`, {
            method: 'DELETE',
            headers: { 'X-User-Id': currentUser.id, 'X-User-Role': currentUser.role }
        });
        if (res.ok) {
            showToast('✅ Deleted', 'User deleted.', 'success');
            loadUsers();
        } else {
            const err = await res.json();
            showToast('❌ Error', err.detail || 'Failed', 'critical');
        }
    } catch(e) { console.warn(e); }
}
window.loadUsers = loadUsers;
window.createUser = createUser;
window.deleteUser = deleteUser;

async function loadZonesAdmin() {
    try {
        const res = await fetch(`${API_BASE}/api/zones/status`);
        if (res.ok) {
            const zones = await res.json();
            const container = document.getElementById('zoneList');
            container.innerHTML = zones.map(z => 
                `<div style="display:flex; justify-content:space-between; padding:4px 0; border-bottom:1px solid #1e2835;">
                    <span>${z.name} (${z.location || 'N/A'})</span>
                    <button onclick="deleteZone(${z.id})" style="background:transparent; border:none; color:#ff3b5c; cursor:pointer;">❌</button>
                </div>`
            ).join('');
        }
    } catch(e) { console.warn('Load zones failed', e); }
}
async function createZone() {
    const name = document.getElementById('newZoneName').value;
    const location = document.getElementById('newZoneLocation').value;
    const apiKey = document.getElementById('newZoneKey').value;
    if (!name || !apiKey) return alert('Fill all fields');
    try {
        const res = await fetch(`${API_BASE}/api/admin/zones`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', 'X-User-Id': currentUser.id, 'X-User-Role': currentUser.role },
            body: JSON.stringify({ name, location, api_key_hash: apiKey })
        });
        if (res.ok) {
            showToast('✅ Zone Created', `Zone ${name} added.`, 'success');
            loadZonesAdmin();
            fetchInitialData();
            document.getElementById('newZoneName').value = '';
            document.getElementById('newZoneLocation').value = '';
            document.getElementById('newZoneKey').value = '';
        } else {
            const err = await res.json();
            showToast('❌ Error', err.detail || 'Failed', 'critical');
        }
    } catch(e) { console.warn(e); }
}
async function deleteZone(zoneId) {
    if (!confirm('Delete this zone and all its data?')) return;
    try {
        const res = await fetch(`${API_BASE}/api/admin/zones/${zoneId}`, {
            method: 'DELETE',
            headers: { 'X-User-Id': currentUser.id, 'X-User-Role': currentUser.role }
        });
        if (res.ok) {
            showToast('✅ Deleted', 'Zone deleted.', 'success');
            loadZonesAdmin();
            fetchInitialData();
        } else {
            const err = await res.json();
            showToast('❌ Error', err.detail || 'Zone has open incidents (RESTRICT)', 'critical');
        }
    } catch(e) { console.warn(e); }
}
window.loadZonesAdmin = loadZonesAdmin;
window.createZone = createZone;
window.deleteZone = deleteZone;

// ROLE CHANGE EVENT
roleSelect.addEventListener('change', (e) => {
    currentUser.role = e.target.value;
    userIdDisplay.textContent = `#${currentUser.id}`;
    showToast('🔄 Role Changed', `Switched to ${currentUser.role}`, 'warning');
    renderPriority();
    
    const adminPanel = document.getElementById('adminPanel');
    if (currentUser.role === 'ADMIN') {
        adminPanel.style.display = 'block';
        loadUsers();
        loadZonesAdmin();
    } else {
        adminPanel.style.display = 'none';
    }
});

// INIT
async function init() {
    await fetchInitialData();
    connectWS();
    startUptime();
    
    const adminPanel = document.getElementById('adminPanel');
    if (currentUser.role === 'ADMIN') {
        adminPanel.style.display = 'block';
        loadUsers();
        loadZonesAdmin();
    }
}
init();