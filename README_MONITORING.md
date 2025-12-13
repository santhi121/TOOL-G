# Site Monitoring System

A comprehensive monitoring solution for tracking the status of remote sites with real-time ping capabilities, beautiful dashboard UI, and interactive map visualization.

## Features

✅ **Beautiful Dashboard UI** - Modern, responsive interface showing all monitored sites
✅ **Real-time Status Monitoring** - Continuous ping monitoring with status updates
✅ **Interactive Map View** - Visualize all sites on an interactive India map
✅ **Device Management** - Add, edit, and delete monitored sites
✅ **Location-based Grouping** - Organize sites by state and city with automatic location mapping
✅ **Status Color-coding** - Visual indicators for site status (Up/Down)
✅ **Response Time Tracking** - Monitor ping response times
✅ **Automatic Refresh** - Configurable auto-refresh intervals
✅ **Database Persistence** - PostgreSQL backend for data storage
✅ **REST API** - Complete API for integration with other systems

## Architecture

```
├── home.html                 # Dashboard frontend
├── index.html                # Original India map (preserved)
├── css/
│   └── dashboard.css         # Dashboard styling
├── js/
│   └── dashboard.js          # Dashboard functionality
├── backend/
│   ├── app.py               # Flask API server
│   ├── requirements.txt      # Python dependencies
│   └── .env.example         # Environment configuration template
├── leaflet/                  # Map library
├── cities.geojson           # Cities geographic data
├── setup.ps1                # Windows setup script
└── setup.sh                 # Linux/Mac setup script
```

## Prerequisites

### System Requirements
- **Python 3.8+**
- **PostgreSQL 12+**
- **Node.js** (optional, for additional tools)

### Installation Steps

#### 1. Install PostgreSQL

**Windows:**
- Download from https://www.postgresql.org/download/windows/
- Install with default settings (port 5432)
- Note the password you set for the `postgres` user
- Add PostgreSQL to your system PATH

**macOS:**
```bash
brew install postgresql
brew services start postgresql
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql
```

#### 2. Install Python Dependencies

Navigate to the backend directory and install required packages:

**Windows:**
```powershell
cd backend
pip install -r requirements.txt
```

**Linux/Mac:**
```bash
cd backend
pip3 install -r requirements.txt
```

#### 3. Configure Database Connection

Edit `backend/.env` with your database credentials:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=mapdb
DB_USER=postgres
DB_PASSWORD=postgres  # Change this to your postgres password
```

## Running the Application

### Option 1: Using Setup Script (Recommended)

**Windows:**
```powershell
.\setup.ps1
```

**Linux/Mac:**
```bash
chmod +x setup.sh
./setup.sh
```

### Option 2: Manual Setup

#### Step 1: Create Database
```bash
psql -U postgres -c "CREATE DATABASE mapdb;"
```

#### Step 2: Start Flask Backend
```bash
cd backend
python app.py          # Windows
python3 app.py         # Linux/Mac
```

The API will start at `http://localhost:5000`

#### Step 3: Serve Frontend Files
Open another terminal and start a web server:

```bash
python -m http.server 8000          # Windows
python3 -m http.server 8000         # Linux/Mac
```

#### Step 4: Access Dashboard
Open your browser and go to:
```
http://localhost:8000/home.html
```

## API Endpoints

### Sites Management

**Get All Sites**
```
GET /api/sites
Response: [{ id, site_name, ip_address, device_name, location, status, last_ping, response_time }, ...]
```

**Get Single Site**
```
GET /api/sites/<id>
Response: { id, site_name, ip_address, device_name, location, status, last_ping, response_time }
```

**Create Site**
```
POST /api/sites
Body: {
  "site_name": "Site Name",
  "ip_address": "192.168.1.1",
  "device_name": "Device Name",
  "location": "City Name",
  "state": "State Name",
  "latitude": 22.5,
  "longitude": 82.8
}
Response: { id, site_name, ... }
```

**Update Site**
```
PUT /api/sites/<id>
Body: { "site_name": "New Name", ... }
Response: { id, site_name, ... }
```

**Delete Site**
```
DELETE /api/sites/<id>
Response: { message: "Site deleted successfully" }
```

### Monitoring

**Manual Poll All Sites**
```
POST /api/sites/poll
Response: { message: "Polling complete", results: [...] }
```

**Start Background Monitoring**
```
POST /api/sites/start-monitor
Response: { message: "Monitoring started" }
```

**Stop Background Monitoring**
```
POST /api/sites/stop-monitor
Response: { message: "Monitoring stopped" }
```

**Health Check**
```
GET /api/health
Response: { status: "ok" }
```

## Dashboard Features

### 1. **Add Site Button**
- Click "➕ Add Site" to open the add site modal
- Enter Site Name, IP Address, Device Name
- Select Location from the dropdown (grouped by State)
- Click "Save Site" to add to database

### 2. **View Map Button**
- Click "🗺️ View Map" to open interactive map
- All sites are plotted on the India map
- Click on site circles to see details popup
- Multiple sites at same location are spaced out for visibility
- Circle color indicates status: Green (UP) / Red (DOWN)

### 3. **Poll Now Button**
- Click "🔄 Poll Now" to manually ping all sites
- Status and response times are updated immediately
- Useful for immediate status check

### 4. **Refresh Rate Selector**
- **Manual**: No automatic refresh
- **Every 5s**: Auto-refresh every 5 seconds
- **Every 10s**: Default, auto-refresh every 10 seconds
- **Every 30s**: Auto-refresh every 30 seconds
- **Every 1m**: Auto-refresh every 1 minute

### 5. **Sites Table**
Displays all monitored sites with:
- Site Name
- IP Address
- Device Name
- Location
- Status (Color-coded badge)
- Last Ping Time
- Response Time
- Action buttons (Edit/Delete)

### 6. **Statistics Cards**
- **Total Sites**: Count of all monitored sites
- **Sites Up**: Count of online sites
- **Sites Down**: Count of offline sites
- **Average Uptime**: Overall uptime percentage

## Database Schema

### sites Table
```sql
CREATE TABLE sites (
    id SERIAL PRIMARY KEY,
    site_name VARCHAR(255) NOT NULL,
    ip_address VARCHAR(15) NOT NULL UNIQUE,
    device_name VARCHAR(255) NOT NULL,
    location VARCHAR(255) NOT NULL,
    state VARCHAR(255),
    latitude FLOAT,
    longitude FLOAT,
    status VARCHAR(10) DEFAULT 'unknown',
    last_ping TIMESTAMP,
    response_time INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### ping_history Table
```sql
CREATE TABLE ping_history (
    id SERIAL PRIMARY KEY,
    site_id INTEGER NOT NULL REFERENCES sites(id) ON DELETE CASCADE,
    status VARCHAR(10),
    response_time INTEGER,
    error_message TEXT,
    ping_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Troubleshooting

### PostgreSQL Connection Error
```
Error: could not connect to server: Connection refused
```
**Solution:**
1. Ensure PostgreSQL is running
2. Check DB_HOST, DB_PORT in .env file
3. Verify postgres user and password

### Port Already in Use
```
Address already in use
```
**Solution:**
- Flask: Change port in `app.py` (line ~250)
- Web Server: Use different port `python -m http.server 9000`

### CORS Error in Console
```
Access to XMLHttpRequest blocked by CORS policy
```
**Solution:**
- Flask-CORS is already installed
- Ensure backend is running on http://localhost:5000
- Check API_BASE in dashboard.js

### Ping Not Working
```
Status always shows 'unknown'
```
**Solution:**
- Windows: Ping command should work by default
- Linux/Mac: Make sure ping is available: `which ping`
- Check IP addresses are valid and reachable
- Firewall may be blocking ICMP packets

## Security Notes

⚠️ **Important for Production:**
1. Change default postgres password in `.env`
2. Use environment variables for sensitive data
3. Add authentication to API endpoints
4. Use HTTPS for frontend
5. Validate and sanitize all inputs
6. Add rate limiting to API endpoints
7. Use connection pooling for database
8. Keep PostgreSQL and dependencies updated

## Performance Tips

1. **Index Optimization**
   ```sql
   CREATE INDEX idx_sites_status ON sites(status);
   CREATE INDEX idx_ping_history_site_id ON ping_history(site_id);
   ```

2. **Database Cleanup**
   - Regular deletion of old ping history records
   - Archive old records periodically

3. **Refresh Rate**
   - Set appropriate refresh interval based on requirements
   - Higher intervals reduce server load

4. **Batch Operations**
   - Poll sites in batches instead of sequentially
   - Use connection pooling

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Opera 76+

## Future Enhancements

- [ ] Email/SMS alerts for site down
- [ ] Historical graphs and analytics
- [ ] User authentication and roles
- [ ] Multi-region monitoring
- [ ] API key management
- [ ] Webhook integrations
- [ ] Mobile app
- [ ] Advanced filtering and search
- [ ] Batch site import/export

## License

This project is provided as-is for monitoring purposes.

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review PostgreSQL and Python versions
3. Check browser console for error messages
4. Review Flask console logs for API errors

## Contact

For setup assistance or feature requests, refer to the documentation above.
