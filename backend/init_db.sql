-- Site Monitoring Database Setup Script
-- Run this script manually if automatic initialization fails

-- Create database
CREATE DATABASE mapdb;

-- Connect to mapdb
\c mapdb

-- Create sites table
CREATE TABLE IF NOT EXISTS sites (
    id SERIAL PRIMARY KEY,
    site_name VARCHAR(255) NOT NULL,
    ip_address VARCHAR(15) NOT NULL UNIQUE,
    device_name VARCHAR(255) NOT NULL,
    location VARCHAR(255) NOT NULL,
    state VARCHAR(255),
    latitude FLOAT,
    longitude FLOAT,
    status VARCHAR(10) DEFAULT 'unknown',
    last_ping TIMESTAMP,
    response_time INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create ping history table
CREATE TABLE IF NOT EXISTS ping_history (
    id SERIAL PRIMARY KEY,
    site_id INTEGER NOT NULL REFERENCES sites(id) ON DELETE CASCADE,
    status VARCHAR(10),
    response_time INTEGER,
    error_message TEXT,
    ping_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better query performance
CREATE INDEX idx_sites_status ON sites(status);
CREATE INDEX idx_sites_ip ON sites(ip_address);
CREATE INDEX idx_ping_history_site_id ON ping_history(site_id);
CREATE INDEX idx_ping_history_timestamp ON ping_history(ping_timestamp);

-- Insert sample data (optional)
INSERT INTO sites (site_name, ip_address, device_name, location, state, latitude, longitude, status)
VALUES 
    ('Head Office Server', '192.168.1.1', 'Router-01', 'Mumbai', 'Maharashtra', 19.0760, 72.8777, 'unknown'),
    ('Regional Server - Delhi', '10.0.1.1', 'Router-02', 'New Delhi', 'Delhi', 28.7041, 77.1025, 'unknown'),
    ('Branch Server - Bangalore', '10.0.2.1', 'Router-03', 'Bangalore', 'Karnataka', 12.9716, 77.5946, 'unknown')
ON CONFLICT (ip_address) DO NOTHING;

-- Grant permissions (if needed)
-- GRANT ALL PRIVILEGES ON DATABASE mapdb TO postgres;

-- Show created tables
\dt

-- Show sample data
SELECT * FROM sites;
