#!/bin/bash
# Site Monitoring System Setup Script for Linux/Mac

echo "========================================"
echo "Site Monitoring System - Setup Script"
echo "========================================"

# Check if Python is installed
echo ""
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "✗ Python not found. Please install Python 3.8+"
    exit 1
fi
echo "✓ Python found: $(python3 --version)"

# Check if PostgreSQL is installed
echo ""
echo "Checking PostgreSQL installation..."
if ! command -v psql &> /dev/null; then
    echo "⚠ PostgreSQL not found. Make sure PostgreSQL is installed"
fi

# Install Python dependencies
echo ""
echo "Installing Python dependencies..."
cd "$(dirname "$0")/backend"
pip3 install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo ""
    echo "Creating .env file..."
    cp ".env.example" ".env"
    echo "✓ .env file created. Please verify database credentials."
fi

# Database setup
echo ""
echo "========================================"
echo "Database Setup"
echo "========================================"
echo ""
echo "Make sure PostgreSQL is running..."
echo "Database name: mapdb"
echo "Database user: postgres"

read -p "Do you want to create/setup the database now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    echo "Setting up database..."
    echo "Database setup script is ready. The app will create tables automatically on first run."
fi

# Start the Flask backend
echo ""
echo "========================================"
echo "Starting Services"
echo "========================================"
echo ""
echo "Starting Flask API server..."
echo "The API will be available at http://localhost:5000"
echo "The dashboard will be available at http://localhost/home.html"
echo ""
echo "Note: Make sure to serve the HTML files using a web server."
echo "Example: python3 -m http.server 8000"
echo "Then access: http://localhost:8000/home.html"
echo ""

python3 app.py
