@echo off
REM Database Setup Script for Site Monitoring System
REM This script creates the PostgreSQL database and tables

echo.
echo ========================================
echo PostgreSQL Database Setup
echo ========================================
echo.

REM Check if psql exists
psql --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: psql command not found
    echo.
    echo Please ensure PostgreSQL is installed and psql is in your PATH
    echo.
    echo To fix:
    echo 1. Install PostgreSQL from https://www.postgresql.org/download/windows/
    echo 2. During installation, check "Add PostgreSQL to PATH"
    echo 3. Restart this script
    echo.
    pause
    exit /b 1
)

echo psql found. Proceeding with database setup...
echo.

setlocal enabledelayedexpansion

REM Get credentials
echo Enter PostgreSQL Credentials:
set /p postgres_password="PostgreSQL password (default: postgres): "
if "!postgres_password!"=="" set postgres_password=postgres

set /p postgres_user="PostgreSQL username (default: postgres): "
if "!postgres_user!"=="" set postgres_user=postgres

set /p db_host="Database host (default: localhost): "
if "!db_host!"=="" set db_host=localhost

echo.
echo Creating database mapdb...

REM Create database
psql -U !postgres_user! -h !db_host! -tc "SELECT 1 FROM pg_database WHERE datname = 'mapdb'" >nul 2>&1
if %errorlevel% neq 0 (
    echo Database does not exist. Creating...
    psql -U !postgres_user! -h !db_host! -c "CREATE DATABASE mapdb;" >nul 2>&1
    if !errorlevel! equ 0 (
        echo OK - Database created
    ) else (
        echo ERROR - Failed to create database
        echo Check your credentials and try again
        pause
        exit /b 1
    )
) else (
    echo OK - Database already exists
)

REM Initialize tables
echo Creating tables...
cd backend
psql -U !postgres_user! -h !db_host! -d mapdb -f init_db.sql >nul 2>&1
if %errorlevel% equ 0 (
    echo OK - Tables created successfully
) else (
    echo ERROR - Failed to create tables
    echo Trying alternative method...
    psql -U !postgres_user! -h !db_host! -d mapdb < init_db.sql
)

REM Create .env file
echo.
echo Creating .env configuration file...
if exist ".env" (
    del .env
)
(
    echo DB_HOST=!db_host!
    echo DB_PORT=5432
    echo DB_NAME=mapdb
    echo DB_USER=!postgres_user!
    echo DB_PASSWORD=!postgres_password!
    echo FLASK_ENV=development
    echo FLASK_DEBUG=True
) > .env

echo OK - .env file created

REM Verify setup
echo.
echo Verifying database setup...
psql -U !postgres_user! -h !db_host! -d mapdb -c "SELECT COUNT(*) as tables_count FROM information_schema.tables WHERE table_schema = 'public';" 2>nul

echo.
echo ========================================
echo Database Setup Complete!
echo ========================================
echo.
echo Database credentials:
echo - Host: !db_host!
echo - Database: mapdb
echo - User: !postgres_user!
echo - Password: ****
echo.
echo Next steps:
echo 1. Run: python -m pip install -r requirements.txt
echo 2. Run: python app.py
echo 3. In another terminal: python -m http.server 8000
echo 4. Visit: http://localhost:8000/home.html
echo.

endlocal
pause
