import sqlite3
import os

backend_dir = os.path.dirname(__file__)
db_path = os.path.join(backend_dir, 'monitoring.db')
sql_path = os.path.join(backend_dir, 'init_db.sql')

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

with open(sql_path, 'r') as f:
    sql_script = f.read()
    conn.executescript(sql_script)

conn.commit()
print("Database initialized successfully")

# Add some test sites
cursor.execute("""INSERT INTO sites (site_name, ip_address, device_name, location, latitude, longitude, status) 
                  VALUES (?, ?, ?, ?, ?, ?, ?)""",
               ('DELHI-IN-1', '192.168.1.100', 'Server-1', 'Delhi', 28.6139, 77.2090, 'up'))
cursor.execute("""INSERT INTO sites (site_name, ip_address, device_name, location, latitude, longitude, status) 
                  VALUES (?, ?, ?, ?, ?, ?, ?)""",
               ('DELHI-IN-2', '192.168.1.101', 'Server-2', 'Delhi', 28.6139, 77.2090, 'up'))
cursor.execute("""INSERT INTO sites (site_name, ip_address, device_name, location, latitude, longitude, status) 
                  VALUES (?, ?, ?, ?, ?, ?, ?)""",
               ('DELHI-IN-3', '192.168.1.102', 'Server-3', 'Delhi', 28.6139, 77.2090, 'down'))
cursor.execute("""INSERT INTO sites (site_name, ip_address, device_name, location, latitude, longitude, status) 
                  VALUES (?, ?, ?, ?, ?, ?, ?)""",
               ('MUMBAI-IN', '192.168.1.103', 'Server-4', 'Mumbai', 19.0760, 72.8777, 'down'))
cursor.execute("""INSERT INTO sites (site_name, ip_address, device_name, location, latitude, longitude, status) 
                  VALUES (?, ?, ?, ?, ?, ?, ?)""",
               ('BANGALORE-IN', '192.168.1.104', 'Server-5', 'Bangalore', 12.9716, 77.5946, 'up'))

conn.commit()
print("Test sites added successfully")
conn.close()
