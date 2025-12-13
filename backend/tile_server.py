#!/usr/bin/env python3
"""
Local Tile Server for serving offline OSM tiles
Serves tiles from the /tiles directory
"""

from flask import Flask, send_file, make_response
from flask_cors import CORS
import os
import sys
from pathlib import Path

app = Flask(__name__)
CORS(app)

# Configuration
TILES_DIR = Path(__file__).parent / 'tiles'  # tiles directory in backend folder
CACHE_DURATION = 86400  # 24 hours

@app.route('/tiles/<int:z>/<int:x>/<int:y>.png')
def get_tile(z, x, y):
    """Serve a tile in XYZ format"""
    tile_path = TILES_DIR / str(z) / str(x) / f'{y}.png'
    
    # Return tile if exists
    if tile_path.exists():
        try:
            response = make_response(send_file(str(tile_path), mimetype='image/png'))
            response.headers['Cache-Control'] = f'public, max-age={CACHE_DURATION}'
            response.headers['Access-Control-Allow-Origin'] = '*'
            response.headers['Access-Control-Allow-Methods'] = 'GET, HEAD, OPTIONS'
            response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
            response.headers['ETag'] = f'"{tile_path.stat().st_mtime_ns}"'
            return response
        except Exception as e:
            print(f"Error serving {z}/{x}/{y}.png: {e}")
            return 'Internal Server Error', 500
    
    # Return 204 for missing tiles (common at different zoom levels)
    return '', 204  # 204 No Content - browser will show placeholder

@app.route('/tiles/<int:z>/<int:x>/<int:y>.png', methods=['HEAD', 'OPTIONS'])
def head_tile(z, x, y):
    """Handle HEAD and OPTIONS requests for tiles"""
    response = make_response('', 200)
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, HEAD, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    return response

@app.route('/tiles/status')
def status():
    """Check tile server status"""
    try:
        # Count available tiles
        if TILES_DIR.exists():
            tile_count = sum(1 for _ in TILES_DIR.rglob('*.png'))
            zoom_levels = sorted([d.name for d in TILES_DIR.iterdir() if d.is_dir()])
            
            return {
                'status': 'online',
                'tiles_directory': str(TILES_DIR),
                'total_tiles': tile_count,
                'zoom_levels': zoom_levels,
                'min_zoom': int(min(zoom_levels)) if zoom_levels else 0,
                'max_zoom': int(max(zoom_levels)) if zoom_levels else 0
            }
        else:
            return {
                'status': 'offline',
                'message': 'Tiles directory not found',
                'path': str(TILES_DIR)
            }, 404
    except Exception as e:
        return {
            'status': 'error',
            'message': str(e)
        }, 500

@app.route('/tiles/info')
def info():
    """Get server information"""
    return {
        'name': 'Offline Tile Server',
        'version': '1.0',
        'tile_format': 'XYZ (Slippy Map)',
        'endpoint': '/tiles/{z}/{x}/{y}.png',
        'attribution': '© OpenStreetMap contributors',
        'license': 'ODbL',
        'usage': {
            'leaflet': 'L.tileLayer("http://localhost:8001/tiles/{z}/{x}/{y}.png")',
            'javascript': 'fetch("http://localhost:8001/tiles/status")'
        }
    }

@app.route('/')
def index():
    """Root endpoint"""
    return """
    <html>
        <head>
            <title>Offline Tile Server</title>
            <style>
                body { font-family: Arial; margin: 40px; background: #f5f5f5; }
                .container { background: white; padding: 20px; border-radius: 8px; max-width: 800px; }
                h1 { color: #333; }
                .endpoint { background: #f0f0f0; padding: 10px; margin: 10px 0; border-radius: 4px; }
                code { background: #e0e0e0; padding: 2px 6px; border-radius: 3px; }
                .status { padding: 10px; background: #d4edda; color: #155724; border-radius: 4px; margin: 10px 0; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🗺️ Offline Tile Server</h1>
                <p>Local OSM tile server for offline mapping</p>
                
                <h2>API Endpoints</h2>
                <div class="endpoint">
                    <strong>/tiles/{z}/{x}/{y}.png</strong><br>
                    Get individual tile at zoom level z, coordinates x/y
                </div>
                <div class="endpoint">
                    <strong>/tiles/status</strong><br>
                    Check server status and available tiles
                </div>
                <div class="endpoint">
                    <strong>/tiles/info</strong><br>
                    Server information and usage examples
                </div>
                
                <h2>Leaflet.js Usage</h2>
                <pre><code>L.tileLayer('http://localhost:8001/tiles/{z}/{x}/{y}.png', {
    minZoom: 3,
    maxZoom: 15,
    attribution: '© OpenStreetMap contributors'
}).addTo(map);</code></pre>
                
                <h2>Test Status</h2>
                <div id="status" class="status">Loading...</div>
                
                <script>
                    fetch('/tiles/status')
                        .then(r => r.json())
                        .then(data => {
                            const msg = data.status === 'online' 
                                ? `✓ Online - ${data.total_tiles} tiles loaded (zoom ${data.min_zoom}-${data.max_zoom})`
                                : `✗ ${data.message}`;
                            document.getElementById('status').textContent = msg;
                        })
                        .catch(e => {
                            document.getElementById('status').textContent = `✗ Connection error: ${e}`;
                        });
                </script>
            </div>
        </body>
    </html>
    """

if __name__ == '__main__':
    print("=" * 60)
    print("Starting Offline Tile Server")
    print("=" * 60)
    print()
    print(f"Tiles directory: {TILES_DIR}")
    print(f"Tiles directory exists: {TILES_DIR.exists()}")
    
    if TILES_DIR.exists():
        tile_count = sum(1 for _ in TILES_DIR.rglob('*.png'))
        print(f"Available tiles: {tile_count}")
    else:
        print("⚠️  Tiles directory not found!")
        print("Run download_tiles.py first to download tiles")
    
    print()
    print("Starting server on http://0.0.0.0:8001")
    print("Access endpoints:")
    print("  - http://localhost:8001/")
    print("  - http://localhost:8001/tiles/status")
    print("  - http://localhost:8001/tiles/info")
    print("  - http://localhost:8001/tiles/{z}/{x}/{y}.png")
    print()
    print("Press Ctrl+C to stop")
    print()
    
    try:
        app.run(host='0.0.0.0', port=8001, debug=False, threaded=True)
    except KeyboardInterrupt:
        print("\nServer stopped")
