// API Configuration
const API_BASE = 'http://localhost:5000/api';

// Global State
let sites = [];
let citiesByState = {};
let map = null;
let autoRefreshInterval = null;
let refreshRate = 10; // Default 10 seconds
let isOnlineMode = navigator.onLine; // Track online/offline status

// Monitor connectivity changes
window.addEventListener('online', () => {
    isOnlineMode = true;
    updateOfflineIndicator();
    showNotification('Connection restored - Online mode', 'success');
});

window.addEventListener('offline', () => {
    isOnlineMode = false;
    updateOfflineIndicator();
    showNotification('Connection lost - Offline mode enabled', 'warning');
});

// ===== INITIALIZATION =====
document.addEventListener('DOMContentLoaded', () => {
    initializeTheme();
    initializeEventListeners();
    loadCities();
    loadSites();
});

function initializeEventListeners() {
    // Buttons
    document.getElementById('addSiteBtn').addEventListener('click', openAddSiteModal);
    document.getElementById('mapBtn').addEventListener('click', openMapModal);
    document.getElementById('pollBtn').addEventListener('click', pollAllSites);
    document.getElementById('clearCacheBtn').addEventListener('click', clearAllCache);
    document.getElementById('themeToggle').addEventListener('click', toggleTheme);
    document.getElementById('refreshRate').addEventListener('change', setRefreshRate);

    // Modal Controls
    document.getElementById('modalClose').addEventListener('click', closeAddSiteModal);
    document.getElementById('formCancel').addEventListener('click', closeAddSiteModal);
    document.getElementById('mapModalClose').addEventListener('click', closeMapModal);
    document.getElementById('addSiteForm').addEventListener('submit', handleAddSite);

    // Modal outside click
    document.getElementById('addSiteModal').addEventListener('click', (e) => {
        if (e.target.id === 'addSiteModal') closeAddSiteModal();
    });
    document.getElementById('mapModal').addEventListener('click', (e) => {
        if (e.target.id === 'mapModal') closeMapModal();
    });
    
    // Initialize offline mode indicator
    updateOfflineIndicator();
}

function updateOfflineIndicator() {
    const indicator = document.getElementById('offlineIndicator');
    // Only show indicator if truly offline (browser reports no network)
    // Don't show on initial page load - let map initialization handle tile status
    if (isOfflineMode() && !navigator.onLine) {
        indicator.classList.remove('online');
        indicator.classList.add('offline');
        indicator.style.display = 'block';
    } else {
        // Hide on page load - will be updated based on actual tile server response
        indicator.style.display = 'none';
    }
}

// ===== LOAD CITIES =====
async function loadCities() {
    try {
        const response = await fetch('cities.geojson');
        const geoData = await response.json();
        
        citiesByState = {};
        geoData.features.forEach(feature => {
            const state = feature.properties.state || 'Unknown';
            const city = feature.properties.city || feature.properties.name;
            
            if (!citiesByState[state]) {
                citiesByState[state] = [];
            }
            citiesByState[state].push({
                name: city,
                coordinates: feature.geometry.coordinates,
                state: state
            });
        });

        populateLocationDropdown();
    } catch (error) {
        console.error('Error loading cities:', error);
    }
}

function populateLocationDropdown() {
    const locationSelect = document.getElementById('location');
    locationSelect.innerHTML = '<option value="">Select a city...</option>';
    
    Object.keys(citiesByState).sort().forEach(state => {
        const optgroup = document.createElement('optgroup');
        optgroup.label = state;
        
        citiesByState[state].sort((a, b) => a.name.localeCompare(b.name)).forEach(city => {
            const option = document.createElement('option');
            option.value = JSON.stringify({name: city.name, state: city.state, coords: city.coordinates});
            option.textContent = city.name;
            optgroup.appendChild(option);
        });
        
        locationSelect.appendChild(optgroup);
    });
}

// ===== LOAD SITES =====
async function loadSites() {
    try {
        const response = await fetch(`${API_BASE}/sites`);
        if (!response.ok) throw new Error('Failed to load sites');
        
        sites = await response.json();
        renderSitesTable();
        updateStatistics();
    } catch (error) {
        console.error('Error loading sites:', error);
        showNotification('Failed to load sites: ' + error.message, 'error');
    }
}

// ===== RENDER SITES TABLE =====
function renderSitesTable() {
    const tbody = document.getElementById('devicesTable');
    const emptyState = document.getElementById('emptyState');
    
    if (sites.length === 0) {
        tbody.innerHTML = '';
        emptyState.style.display = 'block';
        return;
    }
    
    emptyState.style.display = 'none';
    tbody.innerHTML = sites.map(site => `
        <tr>
            <td><strong>${escapeHtml(site.site_name)}</strong></td>
            <td><code>${escapeHtml(site.ip_address)}</code></td>
            <td>${escapeHtml(site.device_name)}</td>
            <td>${escapeHtml(site.location)}</td>
            <td>${renderStatusBadge(site.status)}</td>
            <td>${formatDate(site.last_ping)}</td>
            <td>${site.response_time ? site.response_time + 'ms' : 'N/A'}</td>
            <td>
                <div class="action-buttons">
                    <button class="action-btn" onclick="editSite(${site.id})">✏️</button>
                    <button class="action-btn delete" onclick="deleteSite(${site.id})">🗑️</button>
                </div>
            </td>
        </tr>
    `).join('');
}

function renderStatusBadge(status) {
    const isUp = status === 'up';
    const statusText = isUp ? 'UP' : 'DOWN';
    const statusClass = isUp ? 'up' : 'down';
    const dotClass = isUp ? 'up' : 'down';
    
    return `
        <span class="status-badge ${statusClass}">
            <span class="status-dot ${dotClass}"></span>
            ${statusText}
        </span>
    `;
}

// ===== UPDATE STATISTICS =====
function updateStatistics() {
    const total = sites.length;
    const up = sites.filter(s => s.status === 'up').length;
    const down = sites.filter(s => s.status === 'down').length;
    const uptime = total > 0 ? Math.round((up / total) * 100) : 0;
    
    document.getElementById('totalSites').textContent = total;
    document.getElementById('upSites').textContent = up;
    document.getElementById('downSites').textContent = down;
    document.getElementById('uptime').textContent = uptime + '%';
}

// ===== MODAL FUNCTIONS =====
function openAddSiteModal() {
    document.getElementById('addSiteForm').reset();
    document.getElementById('addSiteModal').classList.add('active');
}

function closeAddSiteModal() {
    document.getElementById('addSiteModal').classList.remove('active');
}

function openMapModal() {
    document.getElementById('mapModal').classList.add('active');
    setTimeout(() => {
        if (!map) {
            initializeMap();
        } else {
            map.invalidateSize();
        }
        renderSitesOnMap();
    }, 100);
}

function closeMapModal() {
    document.getElementById('mapModal').classList.remove('active');
}

// ===== MAP FUNCTIONS =====
function initializeMap() {
    map = L.map('map', {
        center: [22.5, 82.8],
        zoom: 5,
        minZoom: 4,
        maxZoom: 15
    });
    
    // Try offline tiles first, then fallback to online
    let offlineTilesWorking = false;
    let onlineTilesWorking = false;
    let offlineErrorCount = 0;
    let onlineErrorCount = 0;
    
    // First, try to use local offline tiles (if available)
    const offlineTileLayer = L.tileLayer('http://localhost:8001/tiles/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors (Offline)',
        minZoom: 3,
        maxZoom: 15,
        errorTileUrl: 'data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256"><rect fill="%23f3f4f6" width="256" height="256"/></svg>',
        crossOrigin: 'anonymous',
        tms: false
    });
    
    // Monitor for offline tile loading
    offlineTileLayer.on('tileerror', function() {
        offlineErrorCount++;
        // If too many errors, consider offline tiles failed
        if (offlineErrorCount > 5 && !offlineTilesWorking) {
            console.log('⚠️ Offline tile server not responding');
            if (!onlineTilesWorking) {
                // Only show offline mode if online also didn't work
                setTimeout(() => {
                    if (!onlineTilesWorking) {
                        showOfflineModeIndicator();
                    }
                }, 2000);
            }
        }
    });
    
    offlineTileLayer.on('tileload', function() {
        if (!offlineTilesWorking) {
            offlineTilesWorking = true;
            console.log('✓ Offline tiles loaded from local server (port 8001)');
            showNotification('Using offline map tiles ✓', 'success');
        }
    });
    
    // Add offline tile layer first
    offlineTileLayer.addTo(map);
    
    // Load online tiles as fallback with a delay
    setTimeout(() => {
        console.log('Attempting to load online tiles as backup...');
        loadOnlineTiles();
    }, 1500);
    
    function loadOnlineTiles() {
        const onlineTileLayer = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors',
            minZoom: 3,
            maxZoom: 19,
            errorTileUrl: 'data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256"><rect fill="%23f3f4f6" width="256" height="256"/></svg>'
        });
        
        onlineTileLayer.on('tileload', function() {
            if (!onlineTilesWorking) {
                onlineTilesWorking = true;
                if (!offlineTilesWorking) {
                    console.log('✓ Online tiles loaded from OpenStreetMap');
                    showNotification('Using online map tiles', 'info');
                }
            }
        });
        
        onlineTileLayer.on('tileerror', function() {
            onlineErrorCount++;
        });
        
        onlineTileLayer.addTo(map);
    }
    
    // Load and render India state boundaries as overlay (works offline)
    loadIndiaGeoJSON();
}

function loadIndiaGeoJSON() {
    // Load and display India state/district boundaries for offline navigation
    fetch('india_state_simplified.geojson')
        .then(response => response.json())
        .then(data => {
            L.geoJSON(data, {
                style: {
                    color: '#888',
                    weight: 1,
                    opacity: 0.3,
                    fillOpacity: 0.05
                }
            }).addTo(map);
        })
        .catch(err => console.log('GeoJSON overlay loading - offline mode enabled'));
}

function showOfflineModeIndicator() {
    const mapElement = document.getElementById('map');
    if (!mapElement.querySelector('.offline-indicator')) {
        const indicator = document.createElement('div');
        indicator.className = 'offline-indicator';
        indicator.innerHTML = '📡 Offline Mode - Map tiles unavailable. Using local geojson data.';
        mapElement.appendChild(indicator);
        
        // Add CSS for the indicator if not present
        if (!document.getElementById('offline-indicator-css')) {
            const style = document.createElement('style');
            style.id = 'offline-indicator-css';
            style.textContent = `
                .offline-indicator {
                    position: absolute;
                    top: 50px;
                    left: 50%;
                    transform: translateX(-50%);
                    background: #fff9e6;
                    color: #92400e;
                    padding: 10px 15px;
                    border: 1px solid #fcd34d;
                    border-radius: 4px;
                    font-size: 12px;
                    z-index: 1000;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }
            `;
            document.head.appendChild(style);
        }
    }
}

function renderSitesOnMap() {
    if (!map) return;
    
    // Clear existing markers
    map.eachLayer((layer) => {
        if (layer instanceof L.Marker || layer instanceof L.CircleMarker) {
            map.removeLayer(layer);
        }
    });
    
    // Group sites by location
    const sitesByLocation = {};
    sites.forEach(site => {
        const key = site.location;
        if (!sitesByLocation[key]) {
            sitesByLocation[key] = [];
        }
        sitesByLocation[key].push(site);
    });
    
    // Add markers for each site
    Object.entries(sitesByLocation).forEach(([location, locationSites]) => {
        // Find city coordinates
        let coords = null;
        for (const state in citiesByState) {
            const city = citiesByState[state].find(c => c.name === location);
            if (city) {
                coords = city.coordinates;
                break;
            }
        }
        
        if (!coords) return;
        
        const hasMultipleSites = locationSites.length > 1;
        
        if (hasMultipleSites) {
            // Create cluster view with offset circles
            locationSites.forEach((site, index) => {
                const angle = (index / locationSites.length) * Math.PI * 2;
                const offsetLat = coords[1] + Math.sin(angle) * 0.02;
                const offsetLng = coords[0] + Math.cos(angle) * 0.02;
                
                addSiteMarker(site, [offsetLat, offsetLng]);
            });
        } else {
            // Single site
            addSiteMarker(locationSites[0], [coords[1], coords[0]]);
        }
    });
}

function addSiteMarker(site, coords) {
    const isUp = site.status === 'up';
    const color = isUp ? '#10b981' : '#ef4444';
    
    const circle = L.circleMarker(coords, {
        radius: 8,
        fillColor: color,
        color: isUp ? '#059669' : '#7f1d1d',
        weight: 2,
        opacity: 1,
        fillOpacity: 0.8
    });
    
    const popupContent = `
        <div style="padding: 10px; font-size: 12px;">
            <strong>${escapeHtml(site.site_name)}</strong><br>
            IP: ${escapeHtml(site.ip_address)}<br>
            Device: ${escapeHtml(site.device_name)}<br>
            Status: <span style="color: ${color}; font-weight: bold;">${site.status.toUpperCase()}</span><br>
            Last Ping: ${formatDate(site.last_ping)}<br>
            Response: ${site.response_time ? site.response_time + 'ms' : 'N/A'}
        </div>
    `;
    
    circle.bindPopup(popupContent);
    circle.addTo(map);
}

// ===== FORM HANDLING =====
async function handleAddSite(e) {
    e.preventDefault();
    
    const siteName = document.getElementById('siteName').value.trim();
    const ipAddress = document.getElementById('ipAddress').value.trim();
    const deviceName = document.getElementById('deviceName').value.trim();
    const locationValue = document.getElementById('location').value;
    
    if (!locationValue) {
        showNotification('Please select a location', 'error');
        return;
    }
    
    try {
        const locationData = JSON.parse(locationValue);
        
        const response = await fetch(`${API_BASE}/sites`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                site_name: siteName,
                ip_address: ipAddress,
                device_name: deviceName,
                location: locationData.name,
                state: locationData.state,
                latitude: locationData.coords[1],
                longitude: locationData.coords[0]
            })
        });
        
        if (!response.ok) throw new Error('Failed to add site');
        
        showNotification('Site added successfully!', 'success');
        closeAddSiteModal();
        loadSites();
    } catch (error) {
        console.error('Error adding site:', error);
        showNotification('Failed to add site: ' + error.message, 'error');
    }
}

// ===== ACTIONS =====
async function deleteSite(id) {
    if (!confirm('Are you sure you want to delete this site?')) return;
    
    try {
        const response = await fetch(`${API_BASE}/sites/${id}`, {
            method: 'DELETE'
        });
        
        if (!response.ok) throw new Error('Failed to delete site');
        
        showNotification('Site deleted successfully!', 'success');
        loadSites();
    } catch (error) {
        console.error('Error deleting site:', error);
        showNotification('Failed to delete site: ' + error.message, 'error');
    }
}

async function editSite(id) {
    // For now, just show a placeholder
    showNotification('Edit feature coming soon!', 'info');
}

async function pollAllSites() {
    try {
        document.getElementById('pollBtn').disabled = true;
        showNotification('Polling all sites...', 'info');
        
        const response = await fetch(`${API_BASE}/sites/poll`, {
            method: 'POST'
        });
        
        if (!response.ok) throw new Error('Failed to poll sites');
        
        await loadSites();
        showNotification('Sites polled successfully!', 'success');
    } catch (error) {
        console.error('Error polling sites:', error);
        showNotification('Failed to poll sites: ' + error.message, 'error');
    } finally {
        document.getElementById('pollBtn').disabled = false;
    }
}

// ===== REFRESH RATE =====
function setRefreshRate(value) {
    refreshRate = parseInt(value) || 0;
    
    // Clear existing interval
    if (autoRefreshInterval) {
        clearInterval(autoRefreshInterval);
        autoRefreshInterval = null;
    }
    
    if (refreshRate > 0) {
        autoRefreshInterval = setInterval(pollAllSites, refreshRate * 1000);
    }
}

// ===== UTILITIES =====
function formatDate(dateStr) {
    if (!dateStr) return 'Never';
    const date = new Date(dateStr);
    const now = new Date();
    const diff = (now - date) / 1000; // seconds
    
    if (diff < 60) return Math.round(diff) + 's ago';
    if (diff < 3600) return Math.round(diff / 60) + 'm ago';
    if (diff < 86400) return Math.round(diff / 3600) + 'h ago';
    
    return date.toLocaleDateString();
}

function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        padding: 16px 24px;
        border-radius: 8px;
        color: white;
        font-weight: 500;
        z-index: 2000;
        animation: slideInRight 0.3s ease;
        max-width: 400px;
    `;
    
    // Set background color based on type
    const colors = {
        'info': '#3b82f6',
        'success': '#10b981',
        'error': '#ef4444',
        'warning': '#f59e0b'
    };
    notification.style.backgroundColor = colors[type] || colors.info;
    
    document.body.appendChild(notification);
    
    // Auto remove after 3 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOutRight 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
    
    console.log(`[${type.toUpperCase()}] ${message}`);
}

// ===== THEME MANAGEMENT =====
function initializeTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    applyTheme(savedTheme);
}

function toggleTheme() {
    const currentTheme = document.body.classList.contains('dark-theme') ? 'dark' : 'light';
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    applyTheme(newTheme);
    localStorage.setItem('theme', newTheme);
}

function applyTheme(theme) {
    const themeToggle = document.getElementById('themeToggle');
    
    if (theme === 'dark') {
        document.body.classList.add('dark-theme');
        themeToggle.textContent = '☀️';
        themeToggle.title = 'Switch to light theme';
    } else {
        document.body.classList.remove('dark-theme');
        themeToggle.textContent = '🌙';
        themeToggle.title = 'Switch to dark theme';
    }
}

// ===== OFFLINE MODE UTILITIES =====

function clearAllCache() {
    try {
        localStorage.clear();
        sessionStorage.clear();
        console.log('✓ All cached data cleared');
        showNotification('Cache cleared! Reload page to refresh data.', 'success');
        setTimeout(() => location.reload(), 1000);
    } catch (e) {
        console.error('Error clearing cache:', e);
    }
}
function isOfflineMode() {
    return !navigator.onLine;
}

function getCachedSites() {
    try {
        const cached = localStorage.getItem('cachedSites');
        return cached ? JSON.parse(cached) : [];
    } catch (e) {
        console.error('Error retrieving cached sites:', e);
        return [];
    }
}

function cacheSites(sitesList) {
    try {
        localStorage.setItem('cachedSites', JSON.stringify(sitesList));
        localStorage.setItem('sitesCacheTime', new Date().toISOString());
    } catch (e) {
        console.error('Error caching sites:', e);
    }
}

// Cache sites whenever they load successfully
const originalLoadSites = window.loadSites;
window.loadSites = async function() {
    try {
        const response = await fetch(`${API_BASE}/sites`);
        if (!response.ok) throw new Error('Failed to load sites');
        
        const sitesData = await response.json();
        sites = sitesData;
        cacheSites(sitesData); // Cache for offline use
        renderSitesTable();
        updateStatistics();
    } catch (error) {
        console.error('Error loading sites:', error);
        
        // Try to use cached data if offline
        if (isOfflineMode()) {
            const cachedSites = getCachedSites();
            if (cachedSites.length > 0) {
                sites = cachedSites;
                renderSitesTable();
                updateStatistics();
                showNotification('Using cached data - Offline mode', 'warning');
            } else {
                showNotification('No cached data available and offline', 'error');
            }
        } else {
            showNotification('Failed to load sites: ' + error.message, 'error');
        }
    }
};
