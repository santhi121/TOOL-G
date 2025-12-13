@echo off
REM Start TOOL-G with all services
REM Requires: Python 3.12, Flask, Flask-CORS installed

setlocal enabledelayedexpansion

echo.
echo ================================
echo   TOOL-G - Multi-Server Launcher
echo ================================
echo.

REM Check Python 3.12
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.12
    pause
    exit /b 1
)

echo Starting services...
echo.

REM Terminal 1: Flask Backend API
echo [1/3] Starting Flask Backend on http://localhost:5000
start "Flask Backend - Port 5000" cmd /k "cd /d "%cd%\backend" && py -3.12 app.py"
timeout /t 2 /nobreak

REM Terminal 2: Static File Server
echo [2/3] Starting Static Server on http://localhost:8000
start "Static Server - Port 8000" cmd /k "cd /d "%cd%" && py -3.12 -m http.server 8000"
timeout /t 2 /nobreak

REM Terminal 3: Offline Tile Server
echo [3/3] Starting Tile Server on http://localhost:8001
start "Tile Server - Port 8001" cmd /k "cd /d "%cd%\backend" && python tile_server.py"
timeout /t 2 /nobreak

echo.
echo ================================
echo   All Services Started!
echo ================================
echo.
echo Access points:
echo   Dashboard:  http://localhost:8000/home.html
echo   Map Tiles:  http://localhost:8001/tiles/status
echo   API:        http://localhost:5000/api/sites
echo.
echo Press any key to close this window...
echo (The three service windows will continue running)
echo.
pause
