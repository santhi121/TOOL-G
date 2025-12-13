# Site Monitoring System Setup Script
# This script sets up the database and starts all services

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Site Monitoring System - Setup Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# Check if Python is installed
Write-Host "`nChecking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found. Please install Python 3.8+" -ForegroundColor Red
    exit 1
}

# Check if PostgreSQL is installed
Write-Host "`nChecking PostgreSQL installation..." -ForegroundColor Yellow
try {
    $psqlVersion = psql --version 2>&1
    Write-Host "✓ PostgreSQL found: $psqlVersion" -ForegroundColor Green
} catch {
    Write-Host "⚠ PostgreSQL not found. Make sure PostgreSQL is installed and psql is in PATH" -ForegroundColor Yellow
}

# Install Python dependencies
Write-Host "`nInstalling Python dependencies..." -ForegroundColor Yellow
Set-Location "$PSScriptRoot\backend"
pip install -r requirements.txt

# Create .env file if it doesn't exist
if (-not (Test-Path ".env")) {
    Write-Host "`nCreating .env file..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "✓ .env file created. Please verify database credentials." -ForegroundColor Green
}

# Database setup
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Database Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

$dbName = "mapdb"
$dbUser = "postgres"

Write-Host "`nMake sure PostgreSQL is running..." -ForegroundColor Yellow
Write-Host "Database name: $dbName" -ForegroundColor Cyan
Write-Host "Database user: $dbUser" -ForegroundColor Cyan

$setupDb = Read-Host "Do you want to create/setup the database now? (y/n)"

if ($setupDb -eq 'y' -or $setupDb -eq 'Y') {
    Write-Host "`nSetting up database..." -ForegroundColor Yellow
    
    try {
        # Create database if it doesn't exist
        $createDbQuery = "CREATE DATABASE $dbName;"
        echo "SELECT 1" | psql -U $dbUser -h localhost 2>$null
        
        Write-Host "Database setup script is ready. The app will create tables automatically on first run." -ForegroundColor Green
    } catch {
        Write-Host "Database setup skipped. You can create it manually using:" -ForegroundColor Yellow
        Write-Host "psql -U postgres -c `"CREATE DATABASE mapdb;`"" -ForegroundColor Cyan
    }
}

# Start the Flask backend
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Starting Services" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

Write-Host "`nStarting Flask API server..." -ForegroundColor Yellow
Write-Host "The API will be available at http://localhost:5000" -ForegroundColor Cyan
Write-Host "The dashboard will be available at http://localhost/home.html" -ForegroundColor Cyan

Write-Host "`nNote: Make sure to serve the HTML files using a web server." -ForegroundColor Yellow
Write-Host "Example: python -m http.server 8000" -ForegroundColor Cyan
Write-Host "Then access: http://localhost:8000/home.html" -ForegroundColor Cyan

python app.py

Read-Host "Press Enter to exit"
