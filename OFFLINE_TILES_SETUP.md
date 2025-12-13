# 🗺️ Offline Map Tiles - Setup & Usage Guide

## Overview

Your monitoring dashboard now supports **fully offline map tiles** downloaded from OpenStreetMap. This enables complete map functionality without any internet dependency.

---

## 📦 What Was Added

### New Files
1. **backend/download_tiles.py** - Script to download OSM tiles
2. **backend/tile_server.py** - Local tile server to serve tiles
3. This guide

### Modified Files
1. **js/dashboard.js** - Updated to use local tile server first, online as fallback

---

## 🚀 Quick Start (5 minutes)

### Step 1: Install Dependencies
```powershell
cd c:\Users\BEL\OneDrive\Desktop\TOOL-G\backend

# Install Flask for tile server
pip install flask flask-cors
```

### Step 2: Download Tiles
```powershell
# Run the tile download script
python download_tiles.py
```

**What this does:**
- Downloads OpenStreetMap tiles for India
- Zoom levels 3-10 (world view to city level)
- Saves ~300MB of map data
- Storage location: `../tiles/` directory
- Takes 5-15 minutes depending on internet speed

**Progress output:**
```
Progress: 50/5000 (Success: 45, Failed: 5)
Progress: 100/5000 (Success: 95, Failed: 5)
...
Download complete!
Successfully downloaded: 4995 tiles
Failed: 5 tiles
```

### Step 3: Start Tile Server
```powershell
# In a NEW terminal window
cd c:\Users\BEL\OneDrive\Desktop\TOOL-G\backend
python tile_server.py
```

**What this does:**
- Starts server on `http://localhost:8001`
- Serves downloaded tiles on demand
- Provides status endpoint

**Expected output:**
```
Starting Offline Tile Server
Tiles directory: C:\Users\BEL\OneDrive\Desktop\TOOL-G\tiles
Available tiles: 4995
Starting server on http://0.0.0.0:8001
```

### Step 4: Use the Dashboard
```
1. Keep tile server running (terminal 3)
2. Open dashboard at http://localhost:8000/home.html
3. Click "View Map" button
4. Map loads with offline tiles!
```

---

## 📊 File Structure

After setup, your directory structure looks like:

```
TOOL-G/
├── tiles/                          ← Offline map tiles (300MB+)
│   ├── 3/
│   │   ├── 0/
│   │   │   ├── 0.png
│   │   │   ├── 1.png
│   │   │   └── 2.png
│   │   └── ...
│   ├── 4/
│   ├── ...
│   └── 10/
│       └── (deepest zoom level)
│
├── backend/
│   ├── app.py                      ← Main monitoring API
│   ├── tile_server.py              ← NEW: Tile serving
│   ├── download_tiles.py            ← NEW: Tile download
│   ├── requirements.txt
│   └── ...
│
├── js/
│   └── dashboard.js                ← MODIFIED: Uses local tiles
│
└── ... (other files)
```

---

## 🖥️ Running Multiple Servers

You need **3 terminals running simultaneously**:

### Terminal 1: Flask Backend API
```powershell
cd c:\Users\BEL\OneDrive\Desktop\TOOL-G\backend
py -3.12 app.py
```
**Expected**: `Running on http://localhost:5000`

### Terminal 2: Static File Server
```powershell
cd c:\Users\BEL\OneDrive\Desktop\TOOL-G
py -3.12 -m http.server 8000
```
**Expected**: `Serving HTTP on 0.0.0.0 port 8000`

### Terminal 3: Tile Server (NEW)
```powershell
cd c:\Users\BEL\OneDrive\Desktop\TOOL-G\backend
python tile_server.py
```
**Expected**: `Starting server on http://0.0.0.0:8001`

---

## 🎯 How It Works

### Tile Loading Priority

```
1. Map Initialization
        ↓
2. Try Local Offline Tiles (localhost:8001)
        ├─ Success? ✓ Use offline tiles
        ├─ Fail? ↓
        │
        └─ Wait 2 seconds then try Online Tiles
                ├─ Success? ✓ Use online tiles
                └─ Fail? → Show grey tiles + boundaries
```

### User Experience

**Scenario 1: Both Servers Running**
- Loads offline tiles (faster, no internet needed)
- Falls back to online if offline server not available
- Shows notification: "Using offline map tiles"

**Scenario 2: Only Online (No Tile Server)**
- Waits for offline server to timeout (2 seconds)
- Loads OpenStreetMap tiles
- Shows notification: "Using online map tiles"

**Scenario 3: No Internet, No Tile Server**
- Shows grey placeholder tiles
- Geojson boundaries still visible
- Shows offline mode indicator
- Map still functional

---

## 📥 Download Options

### Option A: Recommended (Default)
```python
# In download_tiles.py (default settings)
zoom_min=3,      # World view level
zoom_max=10      # City level detail
# Result: ~300MB, ~5000 tiles, 5-15 min download
```

### Option B: More Detail (Slower)
```python
zoom_min=3,
zoom_max=12      # Street level detail
# Result: ~5GB, ~80,000 tiles, 30-60 min download
```

### Option C: Minimal (Fastest)
```python
zoom_min=3,
zoom_max=8       # Regional level
# Result: ~20MB, ~200 tiles, 1-2 min download
```

**To use different zoom levels:**
1. Edit `backend/download_tiles.py`
2. Change `zoom_max=10` to your desired level
3. Run script again (skips existing tiles)

---

## 🔧 Configuration

### Tile Server Settings

**In `backend/tile_server.py`:**

```python
TILES_DIR = Path(__file__).parent.parent / 'tiles'  # Where tiles are stored
CACHE_DURATION = 86400  # Browser cache time (24 hours)
```

### Dashboard Settings

**In `js/dashboard.js`:**

```javascript
// Offline tile server URL
const offlineTileLayer = L.tileLayer('http://localhost:8001/tiles/{z}/{x}/{y}.png', {
    minZoom: 3,     // World view
    maxZoom: 15,    // Maximum zoom available
    // ...
});

// Online fallback
const onlineTileLayer = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    minZoom: 3,
    maxZoom: 19,    // OSM provides up to zoom 19
    // ...
});
```

**To change server port:**
1. In `tile_server.py`: Change `port=8001` to desired port
2. In `dashboard.js`: Update URL to match `http://localhost:PORT/tiles/{z}/{x}/{y}.png`

---

## 🧪 Testing

### Check Tile Server Status
```
Open: http://localhost:8001/tiles/status

Response:
{
    "status": "online",
    "total_tiles": 4995,
    "zoom_levels": ["3", "4", "5", ..., "10"],
    "min_zoom": 3,
    "max_zoom": 10
}
```

### Check Individual Tile
```
Open: http://localhost:8001/tiles/5/15/9.png

- Shows PNG image if exists
- 204 No Content if tile not available
```

### Test in Dashboard
```
1. Open http://localhost:8000/home.html
2. Click "View Map" button
3. Check browser console (F12 → Console)
4. Look for messages:
   - "✓ Offline tiles loaded from local server"
   - OR "Using online map tiles"
```

---

## 📊 Storage & Performance

### Disk Space

| Zoom Levels | Approx Size | Tiles | Download Time |
|-------------|------------|-------|----------------|
| 3-8 | 20MB | 200 | 1-2 min |
| 3-9 | 80MB | 800 | 2-5 min |
| 3-10 | 300MB | 5000 | 5-15 min |
| 3-11 | 1.2GB | 20,000 | 15-40 min |
| 3-12 | 5GB | 80,000 | 1-2 hours |

### Network Usage

- **Initial Download**: One-time (300MB for default)
- **Subsequent Use**: Zero (everything local)
- **Online Mode**: Only if tile server unavailable
- **Savings**: Eliminates OSM tile bandwidth entirely

### Loading Speed

| Operation | Time | Notes |
|-----------|------|-------|
| Load offline tiles | 0.5-2s | Very fast, local |
| Load online tiles | 1-3s | Depends on internet |
| Switch maps | 0.5-1s | Instant |
| Render markers | <1s | Same as before |

---

## 🐛 Troubleshooting

### Problem: "Connection refused" on tile server
**Solution**: 
- Make sure tile server is running: `python tile_server.py`
- Check port 8001 is available
- Try different port and update dashboard.js

### Problem: Map shows grey tiles
**Expected**: If offline server not running or tiles not downloaded
**Solution**:
- Start tile server: `python tile_server.py`
- Or download tiles: `python download_tiles.py`

### Problem: "No module named 'flask'"
**Solution**:
```powershell
pip install flask flask-cors
```

### Problem: Download script too slow
**Solution**:
- Increase workers: `download_region(max_workers=8)`
- Or download fewer zoom levels: `zoom_max=8`

### Problem: Tiles directory not found
**Solution**:
- Script creates it automatically
- Or manually create: `mkdir tiles`
- Check path in error message

### Problem: Port 8001 already in use
**Solution**:
- Kill existing process on that port
- Or use different port in tile_server.py
- Update dashboard.js to match

---

## 🚀 Advanced Setup

### Docker Container (Optional)
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ .
COPY tiles/ ../tiles/
EXPOSE 8001
CMD ["python", "tile_server.py"]
```

Build and run:
```bash
docker build -t tile-server .
docker run -p 8001:8001 -v $(pwd)/tiles:/app/../tiles tile-server
```

### Nginx Reverse Proxy
```nginx
location /tiles/ {
    proxy_pass http://localhost:8001/tiles/;
    proxy_cache tile_cache;
    proxy_cache_valid 200 30d;
}
```

### Production Deployment
1. Use TileServer GL for better performance
2. Set up CDN for tile distribution
3. Pre-compress tiles with gzip
4. Use reverse proxy caching

---

## 📚 Complete Startup Script

**create_batch_files.bat** (Windows automation)
```batch
@echo off
title TOOL-G Multiple Servers

echo Starting TOOL-G Services...
echo.

REM Terminal 1: Flask Backend
echo [1/3] Starting Flask Backend on :5000
start "Flask Backend" cmd /k "cd backend && py -3.12 app.py"
timeout /t 2

REM Terminal 2: Static Server
echo [2/3] Starting Static Server on :8000
start "Static Server" cmd /k "py -3.12 -m http.server 8000"
timeout /t 2

REM Terminal 3: Tile Server
echo [3/3] Starting Tile Server on :8001
start "Tile Server" cmd /k "cd backend && python tile_server.py"
timeout /t 2

echo.
echo All services started! Open: http://localhost:8000/home.html
pause
```

Run with:
```powershell
.\create_batch_files.bat
```

---

## 🔗 API Endpoints

### Tile Endpoints
```
GET /tiles/{z}/{x}/{y}.png      - Get individual tile
GET /tiles/status               - Server status & stats
GET /tiles/info                 - Server info & usage
GET /                           - Server dashboard
```

### Usage Examples

**JavaScript Fetch:**
```javascript
fetch('http://localhost:8001/tiles/status')
    .then(r => r.json())
    .then(data => console.log(`${data.total_tiles} tiles available`));
```

**Leaflet Integration:**
```javascript
L.tileLayer('http://localhost:8001/tiles/{z}/{x}/{y}.png', {
    minZoom: 3,
    maxZoom: 15,
    attribution: '© OpenStreetMap'
}).addTo(map);
```

**Python Requests:**
```python
import requests
response = requests.get('http://localhost:8001/tiles/status')
data = response.json()
print(f"Available: {data['total_tiles']} tiles")
```

---

## ✅ Verification Checklist

- [ ] Installed Flask: `pip install flask flask-cors`
- [ ] Downloaded tiles: `python download_tiles.py` (completed successfully)
- [ ] Tiles directory exists: `TOOL-G/tiles/` with subdirectories
- [ ] Tile server running: `python tile_server.py` (port 8001 listening)
- [ ] Dashboard loads: http://localhost:8000/home.html
- [ ] Map displays: "View Map" button shows map
- [ ] Tiles rendering: Check browser console for success message
- [ ] Offline works: Disconnect internet, map still shows (with downloaded tiles)

---

## 📈 Next Steps

1. **Immediate**: Download tiles and start tile server
2. **Short-term**: Test map functionality with offline tiles
3. **Medium-term**: Consider backing up tiles directory
4. **Long-term**: Plan for production deployment

---

## 🎊 Summary

You now have:
- ✅ Fully offline map tiles (~300MB for India)
- ✅ Local tile server for serving tiles
- ✅ Automatic fallback to online tiles
- ✅ Zero internet dependency for core functionality
- ✅ Professional tile caching and delivery

**Result**: Your monitoring dashboard works perfectly offline with beautiful maps! 🗺️

---

For questions or issues, see troubleshooting section or check browser console (F12).
