@echo off
REM Site Monitoring System - Quick Start for Windows

echo.
echo ========================================
echo Site Monitoring System - Quick Start
echo ========================================
echo.

REM Check Python
echo Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found. Please install Python 3.8+
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo OK - Python found

REM Check PostgreSQL
echo Checking PostgreSQL installation...
psql --version >nul 2>&1
if %errorlevel% neq 0 (
    echo WARNING: PostgreSQL not found in PATH
    echo Please ensure PostgreSQL is installed and accessible
    echo Download from: https://www.postgresql.org/download/windows/
)

REM Install dependencies
echo.
echo Installing Python dependencies...
cd backend
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

REM Create database
echo.
echo ========================================
echo Database Setup
echo ========================================
echo.
echo PostgreSQL Details:
echo - Host: localhost
echo - Port: 5432
echo - Database: mapdb
echo - User: postgres
echo.

setlocal enabledelayedexpansion
set /p db_password="Enter PostgreSQL password (default: postgres): "
if "!db_password!"=="" set db_password=postgres

REM Update .env file
if exist ".env" (
    del .env
)
(
    echo DB_HOST=localhost
    echo DB_PORT=5432
    echo DB_NAME=mapdb
    echo DB_USER=postgres
    echo DB_PASSWORD=!db_password!
) > .env

echo .env file created

REM Try to create database
echo Creating database...
psql -U postgres -h localhost -tc "SELECT 1 FROM pg_database WHERE datname = 'mapdb'" >nul 2>&1
if %errorlevel% neq 0 (
    echo createdb -U postgres -h localhost mapdb >nul 2>&1
)

REM Start Flask
echo.
echo ========================================
echo Starting Services
echo ========================================
echo.
echo Flask API starting on http://localhost:5000
echo Dashboard will be available at http://localhost:8000/home.html
echo.

start "" cmd /k "cd ..&& python -m http.server 8000"

python app.py

endlocal
pause
