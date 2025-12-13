# Site Monitoring System - Quick Start Guide

## 🚀 5-Minute Setup

### Prerequisites
- Python 3.8+ installed
- PostgreSQL 12+ installed and running
- Modern web browser

### Windows Users

1. **Open Command Prompt or PowerShell** in the TOOL-G folder

2. **Run the quick start script:**
   ```
   start.bat
   ```

3. **Wait for "Flask running on..." message**

4. **Open browser and visit:**
   ```
   http://localhost:8000/home.html
   ```

### Linux/Mac Users

1. **Open Terminal** in the TOOL-G folder

2. **Run the setup script:**
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

3. **In another terminal, start the web server:**
   ```bash
   python3 -m http.server 8000
   ```

4. **Open browser and visit:**
   ```
   http://localhost:8000/home.html
   ```

---

## 📋 Manual Setup (If Scripts Fail)

### Step 1: Install Python Dependencies
```bash
cd backend
pip install -r requirements.txt    # Windows
pip3 install -r requirements.txt   # Linux/Mac
```

### Step 2: Create Database
**Option A: Via psql (Recommended)**
```bash
psql -U postgres -f init_db.sql
```

**Option B: Manually in psql**
```bash
psql -U postgres
CREATE DATABASE mapdb;
\c mapdb
\i init_db.sql
\q
```

**Option C: Let Flask create it**
- Just start Flask, it will create tables automatically

### Step 3: Configure Database
Edit `backend/.env`:
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=mapdb
DB_USER=postgres
DB_PASSWORD=postgres
```

### Step 4: Start Flask Backend
```bash
cd backend
python app.py      # Windows
python3 app.py     # Linux/Mac
```

You should see:
```
WARNING: This is a development server. Do not use it in production.
 * Running on http://127.0.0.1:5000
```

### Step 5: Start Web Server
Open another terminal:
```bash
python -m http.server 8000        # Windows
python3 -m http.server 8000       # Linux/Mac
```

### Step 6: Access Dashboard
Open browser: `http://localhost:8000/home.html`

---

## 🎯 First Steps in Dashboard

### 1. Add Your First Site
- Click **➕ Add Site** button
- Fill in:
  - **Site Name**: e.g., "Main Server"
  - **IP Address**: e.g., "192.168.1.1"
  - **Device Name**: e.g., "Router-01"
  - **Location**: Select from dropdown
- Click **Save Site**

### 2. Check Status
- Sites appear in the table below
- Status shows as "UP" (green) or "DOWN" (red)
- The system automatically pings every 10 seconds

### 3. View on Map
- Click **🗺️ View Map**
- All your sites appear as colored circles:
  - 🟢 **Green** = Site is UP
  - 🔴 **Red** = Site is DOWN
- Click circles for details

### 4. Manual Refresh
- Click **🔄 Poll Now** to immediately ping all sites

### 5. Set Auto-Refresh
- Choose from **Refresh Rate** dropdown:
  - Manual: No auto-refresh
  - 5s, 10s, 30s, 1m intervals

---

## 🔧 Troubleshooting

### "Cannot connect to database"
```
psql -U postgres -c "SELECT version();"
```
- If this fails, PostgreSQL is not running
- Start PostgreSQL service

### "Address already in use"
Change ports:
```bash
python -m http.server 9000        # Use port 9000 instead
```
Then visit: `http://localhost:9000/home.html`

### "Module not found" error
Reinstall dependencies:
```bash
pip install --upgrade -r requirements.txt
```

### Sites not pinging
- Check IP addresses are reachable: `ping 192.168.1.1`
- Firewall may block ICMP
- Check Flask console for errors

### Map not showing
- Make sure geojson files exist in root folder
- Check browser console (F12) for errors
- Refresh page

---

## 📊 Understanding the Dashboard

```
┌─────────────────────────────────────────────────────────┐
│  📊 Site Monitoring Dashboard  [Add Site] [Map] [Poll]   │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  Statistics:                                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐
│  │ 5 Total  │  │ 4 Up     │  │ 1 Down   │  │ 80%      │
│  │  Sites   │  │  Sites   │  │  Sites   │  │ Uptime   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘
│                                                          │
│  Active Sites:                                          │
│  ┌──────────────────────────────────────────────────────┐
│  │ Site Name │ IP │ Device │ Location │ Status │ ...    │
│  ├──────────────────────────────────────────────────────┤
│  │ Main Srv  │... │Router-01│Mumbai  │🟢 UP  │ [Edit] │
│  │ Branch 1  │... │Router-02│Delhi   │🟢 UP  │ [Edit] │
│  │ Branch 2  │... │Router-03│Bangalore│🔴 DOWN│ [Edit] │
│  └──────────────────────────────────────────────────────┘
│                                                          │
└─────────────────────────────────────────────────────────┘
```

**Columns:**
- **Site Name**: Unique identifier
- **IP Address**: For pinging
- **Device Name**: Equipment identifier
- **Location**: City/Region
- **Status**: 🟢 UP or 🔴 DOWN
- **Last Ping**: When last status was checked
- **Response Time**: Ping response in milliseconds
- **Actions**: Edit or Delete site

---

## 🗺️ Map Features

- **Interactive**: Zoom and pan around India
- **Color-coded**: Green (UP) vs Red (DOWN)
- **Clustered**: Multiple sites at same location are spaced out
- **Popups**: Click site circle to see full details
- **Real-time**: Updates with auto-refresh

---

## ⚙️ Advanced Configuration

### Change Ping Interval
Edit `backend/app.py` line ~220:
```python
time.sleep(30)  # Change 30 to your preferred seconds
```

### Change Database
Edit `backend/.env`:
```
DB_HOST=your.database.server
DB_PORT=5432
DB_NAME=your_db_name
DB_USER=your_user
DB_PASSWORD=your_password
```

### Auto-start Monitoring
The Flask app will auto-create necessary database tables on first run.

---

## 📝 Sample Sites to Add

Test the system with these sample IPs:

| Site Name | IP | Device | Location |
|-----------|-----|--------|----------|
| Google DNS | 8.8.8.8 | Public | Mumbai |
| Cloudflare | 1.1.1.1 | Public | Delhi |
| Your Router | 192.168.1.1 | Router | Home |

---

## 📞 Common Questions

**Q: How often does it ping?**
A: Every 30 seconds by default. Configure with Refresh Rate dropdown.

**Q: Can I change the ping interval?**
A: Yes, select from dropdown (5s, 10s, 30s, 1m) or Manual.

**Q: Can I delete a site?**
A: Yes, click 🗑️ button in Actions column (careful - no undo).

**Q: Where is the data stored?**
A: PostgreSQL database (mapdb).

**Q: Can I export the data?**
A: Currently no, but you can access via API.

**Q: How many sites can I monitor?**
A: Unlimited (limited by database and network).

---

## 🔗 Useful Links

- **Dashboard**: http://localhost:8000/home.html
- **API Docs**: Check README_MONITORING.md
- **Original Map**: http://localhost:8000/index.html
- **Database**: psql -U postgres -d mapdb

---

## 🆘 Need Help?

1. Check if all services are running:
   - Flask: http://localhost:5000/api/health
   - Web Server: http://localhost:8000

2. Review logs:
   - Flask console
   - Browser console (F12)
   - PostgreSQL logs

3. Restart everything:
   ```bash
   # Terminal 1: Stop Flask (Ctrl+C)
   # Terminal 2: Stop web server (Ctrl+C)
   # Restart both
   ```

---

**Happy Monitoring! 🎉**
