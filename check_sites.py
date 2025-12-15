import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'backend', 'monitoring.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print("Tables found:", [t[0] for t in tables])

# Get sites
try:
    cursor.execute("SELECT site_name, location, latitude, longitude, status FROM sites LIMIT 10")
    rows = cursor.fetchall()
    print("\nSites in database:")
    for row in rows:
        print(f"  {row[0]}: location='{row[1]}' lat={row[2]}, lon={row[3]}, status={row[4]}")
except Exception as e:
    print(f"Error querying sites: {e}")

conn.close()
