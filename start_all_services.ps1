#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Start all TOOL-G services: Flask API, Static Server, Tile Server

.DESCRIPTION
    Launches three separate PowerShell windows for:
    1. Flask Backend API (localhost:5000)
    2. Static File Server (localhost:8000)
    3. Offline Tile Server (localhost:8001)

.EXAMPLE
    .\start_all_services.ps1
#>

param(
    [switch]$NoTiles = $false,
    [int]$ApiPort = 5000,
    [int]$StaticPort = 8000,
    [int]$TilePort = 8001
)

Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "  TOOL-G - Multi-Server Launcher" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python installed: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found. Please install Python 3.12" -ForegroundColor Red
    exit 1
}

# Get script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host ""
Write-Host "Starting services..." -ForegroundColor Yellow
Write-Host ""

# Terminal 1: Flask Backend API
Write-Host "[1/3] Starting Flask Backend on port $ApiPort..." -ForegroundColor Cyan
Start-Process pwsh -ArgumentList "-NoExit", "-Command", "cd '$scriptDir\backend'; py -3.12 app.py" -WindowStyle Normal
Start-Sleep -Seconds 2

# Terminal 2: Static File Server
Write-Host "[2/3] Starting Static Server on port $StaticPort..." -ForegroundColor Cyan
Start-Process pwsh -ArgumentList "-NoExit", "-Command", "cd '$scriptDir'; py -3.12 -m http.server $StaticPort" -WindowStyle Normal
Start-Sleep -Seconds 2

# Terminal 3: Offline Tile Server (optional)
if (-not $NoTiles) {
    Write-Host "[3/3] Starting Tile Server on port $TilePort..." -ForegroundColor Cyan
    Start-Process pwsh -ArgumentList "-NoExit", "-Command", "cd '$scriptDir\backend'; python tile_server.py" -WindowStyle Normal
    Start-Sleep -Seconds 2
} else {
    Write-Host "[3/3] Tile Server skipped (use -NoTiles flag)" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "================================" -ForegroundColor Green
Write-Host "  All Services Started!" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Green
Write-Host ""

Write-Host "Access points:" -ForegroundColor Yellow
Write-Host "  Dashboard:  http://localhost:$StaticPort/home.html" -ForegroundColor Cyan
Write-Host "  Map Tiles:  http://localhost:$TilePort/tiles/status" -ForegroundColor Cyan
Write-Host "  API:        http://localhost:$ApiPort/api/sites" -ForegroundColor Cyan
Write-Host ""

Write-Host "Note: Close this window when done. Service windows will continue running." -ForegroundColor Gray
Write-Host ""

# Keep main window open
Read-Host "Press Enter to close this window (services continue in separate windows)"
