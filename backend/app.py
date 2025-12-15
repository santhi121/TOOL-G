"""
Site Monitoring Backend API
Flask application for managing and monitoring sites
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime
import os
from dotenv import load_dotenv
import subprocess
import threading
import time

# Load environment variables
load_dotenv()

# Flask app initialization
app = Flask(__name__)
CORS(app)

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', '5432'),
    'database': os.getenv('DB_NAME', 'mapdb'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'postgres')
}

# Global state for background ping service
ping_thread = None
ping_running = False

# ===== DATABASE FUNCTIONS =====
def get_db_connection():
    """Get database connection"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"Database connection error: {e}")
        raise

def init_db():
    """Initialize database tables"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Create tables
        cur.execute("""
            CREATE TABLE IF NOT EXISTS sites (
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
            )
        """)
        
        cur.execute("""
            CREATE TABLE IF NOT EXISTS ping_history (
                id SERIAL PRIMARY KEY,
                site_id INTEGER NOT NULL REFERENCES sites(id) ON DELETE CASCADE,
                status VARCHAR(10),
                response_time INTEGER,
                error_message TEXT,
                ping_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create index for faster queries
        cur.execute("""
            CREATE INDEX IF NOT EXISTS idx_sites_status ON sites(status)
        """)
        
        cur.execute("""
            CREATE INDEX IF NOT EXISTS idx_ping_history_site_id ON ping_history(site_id)
        """)
        
        conn.commit()
        print("Database initialized successfully")
        return True
    except Exception as e:
        print(f"Database initialization error: {e}")
        return False
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

# ===== API ENDPOINTS =====

@app.route('/api/sites', methods=['GET'])
def get_sites():
    """Get all sites"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("""
            SELECT * FROM sites ORDER BY created_at DESC
        """)
        
        sites = cur.fetchall()
        cur.close()
        conn.close()
        
        return jsonify(sites), 200
    except Exception as e:
        print(f"Error getting sites: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/sites/<int:site_id>', methods=['GET'])
def get_site(site_id):
    """Get single site"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("SELECT * FROM sites WHERE id = %s", (site_id,))
        site = cur.fetchone()
        cur.close()
        conn.close()
        
        if not site:
            return jsonify({'error': 'Site not found'}), 404
        
        return jsonify(site), 200
    except Exception as e:
        print(f"Error getting site: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/sites', methods=['POST'])
def create_site():
    """Create new site"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required = ['site_name', 'ip_address', 'device_name', 'location']
        if not all(field in data for field in required):
            return jsonify({'error': 'Missing required fields'}), 400
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("""
            INSERT INTO sites 
            (site_name, ip_address, device_name, location, state, latitude, longitude, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING *
        """, (
            data['site_name'],
            data['ip_address'],
            data['device_name'],
            data['location'],
            data.get('state', ''),
            data.get('latitude'),
            data.get('longitude'),
            'unknown'
        ))
        
        new_site = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify(dict(new_site)), 201
    except psycopg2.IntegrityError as e:
        if 'ip_address' in str(e):
            return jsonify({'error': 'IP address already exists'}), 400
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        print(f"Error creating site: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/sites/<int:site_id>', methods=['PUT'])
def update_site(site_id):
    """Update site"""
    try:
        data = request.get_json()
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        # Build dynamic update query
        fields = []
        values = []
        allowed_fields = ['site_name', 'ip_address', 'device_name', 'location', 'state', 'latitude', 'longitude']
        
        for field in allowed_fields:
            if field in data:
                fields.append(f"{field} = %s")
                values.append(data[field])
        
        if not fields:
            return jsonify({'error': 'No fields to update'}), 400
        
        values.append(site_id)
        
        query = f"UPDATE sites SET {', '.join(fields)}, updated_at = CURRENT_TIMESTAMP WHERE id = %s RETURNING *"
        cur.execute(query, values)
        updated_site = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        
        if not updated_site:
            return jsonify({'error': 'Site not found'}), 404
        
        return jsonify(dict(updated_site)), 200
    except Exception as e:
        print(f"Error updating site: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/sites/<int:site_id>', methods=['DELETE'])
def delete_site(site_id):
    """Delete site"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("DELETE FROM sites WHERE id = %s", (site_id,))
        
        if cur.rowcount == 0:
            conn.close()
            return jsonify({'error': 'Site not found'}), 404
        
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify({'message': 'Site deleted successfully'}), 200
    except Exception as e:
        print(f"Error deleting site: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/sites/poll', methods=['POST'])
def poll_sites():
    """Manually poll all sites"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("SELECT * FROM sites")
        sites = cur.fetchall()
        cur.close()
        conn.close()
        
        results = []
        for site in sites:
            status, response_time, error = ping_host(site['ip_address'])
            results.append({
                'id': site['id'],
                'status': status,
                'response_time': response_time
            })
            update_site_status(site['id'], status, response_time, error)
        
        return jsonify({'message': 'Polling complete', 'results': results}), 200
    except Exception as e:
        print(f"Error polling sites: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/sites/start-monitor', methods=['POST'])
def start_monitor():
    """Start background monitoring"""
    global ping_thread, ping_running
    
    if ping_running:
        return jsonify({'message': 'Monitoring already running'}), 200
    
    _start_background_monitor()
    return jsonify({'message': 'Monitoring started'}), 200

def _start_background_monitor():
    """Initialize background monitoring (without Flask context)"""
    global ping_thread, ping_running
    
    if ping_running:
        return
    
    ping_running = True
    ping_thread = threading.Thread(target=background_ping_service, daemon=True)
    ping_thread.start()
    print("✓ Background monitoring service started")

@app.route('/api/sites/stop-monitor', methods=['POST'])
def stop_monitor():
    """Stop background monitoring"""
    global ping_running
    ping_running = False
    return jsonify({'message': 'Monitoring stopped'}), 200

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok'}), 200

# ===== PING FUNCTIONS =====

def ping_host(ip_address):
    """Ping a host and return status"""
    try:
        # Windows ping command
        response = subprocess.run(
            ['ping', '-n', '1', '-w', '2000', ip_address],
            capture_output=True,
            timeout=3
        )
        
        if response.returncode == 0:
            # Extract response time from output
            output = response.stdout.decode()
            if 'time=' in output:
                time_str = output.split('time=')[1].split('ms')[0].strip()
                response_time = int(time_str)
                return 'up', response_time, None
            return 'up', None, None
        else:
            return 'down', None, 'Ping timeout or unreachable'
    except Exception as e:
        return 'down', None, str(e)

def update_site_status(site_id, status, response_time, error):
    """Update site status in database"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Update sites table
        cur.execute("""
            UPDATE sites 
            SET status = %s, last_ping = CURRENT_TIMESTAMP, response_time = %s, updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
        """, (status, response_time, site_id))
        
        # Insert into ping history
        cur.execute("""
            INSERT INTO ping_history (site_id, status, response_time, error_message)
            VALUES (%s, %s, %s, %s)
        """, (site_id, status, response_time, error))
        
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error updating site status: {e}")

def background_ping_service():
    """Background service to continuously ping sites"""
    global ping_running
    
    while ping_running:
        try:
            conn = get_db_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)
            
            cur.execute("SELECT * FROM sites")
            sites = cur.fetchall()
            cur.close()
            conn.close()
            
            for site in sites:
                status, response_time, error = ping_host(site['ip_address'])
                update_site_status(site['id'], status, response_time, error)
                print(f"Pinged {site['site_name']} ({site['ip_address']}): {status}")
            
            # Sleep for 5 seconds before next ping (faster status updates)
            time.sleep(5)
        except Exception as e:
            print(f"Background ping service error: {e}")
            time.sleep(5)

# ===== MAIN =====

if __name__ == '__main__':
    # Initialize database
    init_db()
    
    # Start background monitoring service automatically (without Flask context)
    _start_background_monitor()
    
    # Start the Flask app
    app.run(debug=True, host='localhost', port=5000)
