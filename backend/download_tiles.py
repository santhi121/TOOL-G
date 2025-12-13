#!/usr/bin/env python3
"""
Download OpenStreetMap tiles for offline use
Focuses on India region with reasonable file sizes
"""

import os
import sys
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import time
from math import pi, sin, cos, log, atan2, tan

class TileDownloader:
    def __init__(self, tiles_dir='tiles', zoom_min=3, zoom_max=10):
        """
        Initialize tile downloader
        zoom_min: Minimum zoom level (3 = world view)
        zoom_max: Maximum zoom level (10 = city level)
        """
        self.tiles_dir = tiles_dir
        self.zoom_min = zoom_min
        self.zoom_max = zoom_max
        self.base_url = "https://tile.openstreetmap.org"
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        self.downloaded = 0
        self.failed = 0
        
    def lat_lon_to_tile(self, lat, lon, z):
        """Convert lat/lon to tile coordinates"""
        n = 2.0 ** z
        x = int((lon + 180.0) / 360.0 * n)
        
        # Clamp latitude to Web Mercator bounds
        lat_rad = lat * pi / 180.0
        y = int((1.0 - log(tan(lat_rad) + 1.0 / cos(lat_rad)) / pi) / 2.0 * n)
        
        return max(0, min(int(n) - 1, x)), max(0, min(int(n) - 1, y))
    
    def get_india_bounds(self):
        """Get approximate tile bounds for India"""
        # India coordinates: 8.4°N to 35.9°N, 68.2°E to 97.2°E
        lat_min, lat_max = 8.4, 35.9
        lon_min, lon_max = 68.2, 97.2
        return {
            'lat_min': lat_min,
            'lat_max': lat_max,
            'lon_min': lon_min,
            'lon_max': lon_max
        }
    
    def download_tile(self, z, x, y, retries=3):
        """Download a single tile"""
        url = f"{self.base_url}/{z}/{x}/{y}.png"
        tile_path = Path(self.tiles_dir) / str(z) / str(x) / f"{y}.png"
        
        # Skip if already exists
        if tile_path.exists():
            return True
        
        # Create directory
        tile_path.parent.mkdir(parents=True, exist_ok=True)
        
        for attempt in range(retries):
            try:
                req = urllib.request.Request(url, headers={'User-Agent': self.user_agent})
                with urllib.request.urlopen(req, timeout=5) as response:
                    with open(tile_path, 'wb') as f:
                        f.write(response.read())
                self.downloaded += 1
                return True
            except (urllib.error.URLError, urllib.error.HTTPError, Exception) as e:
                if attempt < retries - 1:
                    time.sleep(0.5)
                else:
                    self.failed += 1
                    return False
        
        return False
    
    def download_region(self, zoom_levels=None, max_workers=4):
        """Download tiles for India region"""
        if zoom_levels is None:
            zoom_levels = range(self.zoom_min, self.zoom_max + 1)
        
        bounds = self.get_india_bounds()
        tiles_to_download = []
        
        print(f"Preparing to download OSM tiles for India")
        print(f"Zoom levels: {self.zoom_min} to {self.zoom_max}")
        print(f"Bounds: {bounds['lat_min']}°-{bounds['lat_max']}°N, {bounds['lon_min']}°-{bounds['lon_max']}°E")
        
        # Calculate tiles for each zoom level
        total_tiles = 0
        for z in zoom_levels:
            # Get tile bounds (note: y increases downward)
            x_min, y_max = self.lat_lon_to_tile(bounds['lat_max'], bounds['lon_min'], z)
            x_max, y_min = self.lat_lon_to_tile(bounds['lat_min'], bounds['lon_max'], z)
            
            # Ensure proper ordering
            x_min, x_max = min(x_min, x_max), max(x_min, x_max)
            y_min, y_max = min(y_min, y_max), max(y_min, y_max)
            
            count_for_zoom = (x_max - x_min + 1) * (y_max - y_min + 1)
            print(f"  Zoom {z}: {count_for_zoom} tiles ({x_min}-{x_max}, {y_min}-{y_max})")
            
            for x in range(x_min, x_max + 1):
                for y in range(y_min, y_max + 1):
                    tiles_to_download.append((z, x, y))
                    total_tiles += 1
        
        print(f"\nTotal tiles to download: {total_tiles}")
        print(f"Using {max_workers} workers...")
        print()
        
        # Download with progress
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {executor.submit(self.download_tile, z, x, y): (z, x, y) 
                      for z, x, y in tiles_to_download}
            
            completed = 0
            for future in as_completed(futures):
                completed += 1
                if completed % 100 == 0 or completed == total_tiles:
                    pct = (completed / total_tiles * 100) if total_tiles > 0 else 0
                    print(f"Progress: {completed}/{total_tiles} ({pct:.1f}%) "
                          f"(Success: {self.downloaded}, Failed: {self.failed})")
        
        print()
        print(f"Download complete!")
        print(f"Successfully downloaded: {self.downloaded} tiles")
        print(f"Failed: {self.failed} tiles")
        print(f"Tiles directory: {os.path.abspath(self.tiles_dir)}")
        
        return True

def main():
    """Main entry point"""
    # Create downloader
    # zoom_max=10 = ~300MB for India
    # zoom_max=11 = ~1.2GB for India
    # zoom_max=12 = ~4.8GB for India (full detail)
    downloader = TileDownloader(
        tiles_dir='tiles',
        zoom_min=3,
        zoom_max=10  # Reasonable for most use cases
    )
    
    print("=" * 60)
    print("OpenStreetMap Offline Tile Downloader")
    print("=" * 60)
    print()
    
    try:
        downloader.download_region(max_workers=4)
        print()
        print("✓ Tiles ready for offline use!")
        print("  Next: Run tile_server.py to serve these tiles")
        
    except KeyboardInterrupt:
        print("\n\nDownload interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nError during download: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
