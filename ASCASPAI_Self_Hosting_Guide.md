# ASCASPAI Self-Hosting Guide

## Overview

This guide provides comprehensive instructions for self-hosting the ASCASPAI (Agricultural Supply Chain Analytics and Smart Production AI) platform on your own infrastructure. ASCASPAI is a Python-based web application built with Streamlit that provides AI-powered agricultural intelligence, crop yield prediction, and supply chain optimization.

## Table of Contents

1. [System Requirements](#system-requirements)
2. [Prerequisites](#prerequisites)
3. [Installation Methods](#installation-methods)
4. [Configuration](#configuration)
5. [Environment Variables](#environment-variables)
6. [Database Setup](#database-setup)
7. [Running the Application](#running-the-application)
8. [Production Deployment](#production-deployment)
9. [Troubleshooting](#troubleshooting)
10. [Maintenance](#maintenance)
11. [Security Considerations](#security-considerations)

## System Requirements

### Minimum Requirements
- **OS**: Linux (Ubuntu 20.04+, CentOS 8+), macOS 11+, Windows 10+
- **CPU**: 2 cores, 2.0 GHz
- **RAM**: 4 GB
- **Storage**: 10 GB free space
- **Network**: Internet connection for API services

### Recommended Requirements
- **OS**: Linux (Ubuntu 22.04 LTS)
- **CPU**: 4+ cores, 2.5+ GHz
- **RAM**: 8+ GB
- **Storage**: 50+ GB SSD
- **Network**: Stable broadband connection

### Production Requirements
- **CPU**: 8+ cores, 3.0+ GHz
- **RAM**: 16+ GB
- **Storage**: 100+ GB SSD with backup
- **Network**: Load balancer, CDN support
- **Security**: SSL certificates, firewall

## Prerequisites

### Required Software
- Python 3.11 or higher
- pip (Python package manager)
- Git
- A web browser

### Optional (for production)
- Docker and Docker Compose
- Nginx (reverse proxy)
- PostgreSQL (database)
- Redis (caching)
- SSL certificates

## Installation Methods

### Method 1: Direct Python Installation

#### Step 1: Clone the Repository
```bash
git clone <repository-url>
cd ascaspai
```

#### Step 2: Create Virtual Environment
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Linux/macOS:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

#### Step 3: Install Dependencies
```bash
# Install all dependencies
pip install -r requirements.txt

# Or install from pyproject.toml
pip install -e .
```

#### Step 4: Verify Installation
```bash
python -c "import streamlit; print('Streamlit version:', streamlit.__version__)"
```

### Method 2: Docker Installation

#### Step 1: Create Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    software-properties-common \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY pyproject.toml .
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd --create-home --shell /bin/bash app \
    && chown -R app:app /app
USER app

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK CMD curl --fail http://localhost:5000/_stcore/health

# Start application
CMD ["streamlit", "run", "app.py", "--server.port=5000", "--server.address=0.0.0.0"]
```

#### Step 2: Create Docker Compose
```yaml
version: '3.8'

services:
  ascaspai:
    build: .
    ports:
      - "5000:5000"
    environment:
      - OPENWEATHER_API_KEY=${OPENWEATHER_API_KEY}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
    volumes:
      - ./data:/app/data
      - ./assets:/app/assets
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/_stcore/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - ascaspai
    restart: unless-stopped

volumes:
  data:
  assets:
```

#### Step 3: Build and Run
```bash
# Build and start services
docker-compose up -d

# View logs
docker-compose logs -f ascaspai

# Stop services
docker-compose down
```

## Configuration

### Streamlit Configuration

Create `.streamlit/config.toml`:
```toml
[server]
headless = true
address = "0.0.0.0"
port = 5000
enableCORS = false
enableXsrfProtection = false

[browser]
gatherUsageStats = false

[theme]
primaryColor = "#2E8B57"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"
```

### Application Configuration

Create `config/app_config.py`:
```python
import os
from dataclasses import dataclass

@dataclass
class AppConfig:
    # Application settings
    APP_NAME = "ASCASPAI"
    APP_VERSION = "1.0.0"
    DEBUG = os.getenv("DEBUG", "false").lower() == "true"
    
    # Server settings
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", 5000))
    
    # API Keys
    OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    
    # Database settings
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///ascaspai.db")
    
    # File paths
    DATA_DIR = os.getenv("DATA_DIR", "./data")
    ASSETS_DIR = os.getenv("ASSETS_DIR", "./assets")
    MODELS_DIR = os.getenv("MODELS_DIR", "./models")
    
    # Security
    SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")
    SESSION_TIMEOUT = int(os.getenv("SESSION_TIMEOUT", 3600))
    
    # Feature flags
    ENABLE_WEATHER_API = os.getenv("ENABLE_WEATHER_API", "true").lower() == "true"
    ENABLE_AI_FEATURES = os.getenv("ENABLE_AI_FEATURES", "true").lower() == "true"
    ENABLE_ANALYTICS = os.getenv("ENABLE_ANALYTICS", "true").lower() == "true"
```

## Environment Variables

Create `.env` file:
```bash
# Application Configuration
DEBUG=false
HOST=0.0.0.0
PORT=5000

# API Keys (Required)
OPENWEATHER_API_KEY=your_openweather_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Database Configuration
DATABASE_URL=postgresql://username:password@localhost:5432/ascaspai

# Security
SECRET_KEY=your-very-secure-secret-key-here
SESSION_TIMEOUT=3600

# Feature Flags
ENABLE_WEATHER_API=true
ENABLE_AI_FEATURES=true
ENABLE_ANALYTICS=true

# File Paths
DATA_DIR=/app/data
ASSETS_DIR=/app/assets
MODELS_DIR=/app/models

# Logging
LOG_LEVEL=INFO
LOG_FILE=/app/logs/ascaspai.log
```

### Getting API Keys

1. **OpenWeatherMap API**:
   - Visit: https://openweathermap.org/api
   - Sign up for free account
   - Get API key from dashboard

2. **OpenAI API**:
   - Visit: https://platform.openai.com/
   - Create account and add payment method
   - Generate API key in settings

3. **Anthropic API**:
   - Visit: https://console.anthropic.com/
   - Create account and add payment method
   - Generate API key in settings

## Database Setup

### SQLite (Default - Development)
No additional setup required. Database file will be created automatically.

### PostgreSQL (Recommended - Production)

#### Installation
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install postgresql postgresql-contrib

# CentOS/RHEL
sudo yum install postgresql-server postgresql-contrib
sudo postgresql-setup initdb
```

#### Configuration
```bash
# Create database and user
sudo -u postgres psql

CREATE DATABASE ascaspai;
CREATE USER ascaspai_user WITH ENCRYPTED PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE ascaspai TO ascaspai_user;
\q
```

#### Connection String
```bash
DATABASE_URL=postgresql://ascaspai_user:secure_password@localhost:5432/ascaspai
```

## Running the Application

### Development Mode
```bash
# Activate virtual environment
source venv/bin/activate

# Set environment variables
export OPENWEATHER_API_KEY="your_key_here"
export OPENAI_API_KEY="your_key_here"
export ANTHROPIC_API_KEY="your_key_here"

# Run the application
streamlit run app.py --server.port 5000
```

### Production Mode
```bash
# Run with gunicorn (recommended)
pip install gunicorn

# Create gunicorn config
cat > gunicorn.conf.py << 'EOF'
bind = "0.0.0.0:5000"
workers = 4
worker_class = "uvicorn.workers.UvicornWorker"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 100
keepalive = 2
timeout = 30
EOF

# Start with gunicorn
gunicorn -c gunicorn.conf.py app:app
```

### Using systemd (Linux)

Create `/etc/systemd/system/ascaspai.service`:
```ini
[Unit]
Description=ASCASPAI Agricultural Intelligence Platform
After=network.target

[Service]
Type=simple
User=ascaspai
Group=ascaspai
WorkingDirectory=/opt/ascaspai
Environment=PATH=/opt/ascaspai/venv/bin
EnvironmentFile=/opt/ascaspai/.env
ExecStart=/opt/ascaspai/venv/bin/streamlit run app.py --server.port 5000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable ascaspai
sudo systemctl start ascaspai
sudo systemctl status ascaspai
```

## Production Deployment

### Nginx Configuration

Create `/etc/nginx/sites-available/ascaspai`:
```nginx
upstream ascaspai {
    server 127.0.0.1:5000;
}

server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /path/to/your/certificate.crt;
    ssl_certificate_key /path/to/your/private.key;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:SSL:10m;

    client_max_body_size 50M;

    location / {
        proxy_pass http://ascaspai;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        proxy_read_timeout 86400;
    }

    location /_stcore/stream {
        proxy_pass http://ascaspai/_stcore/stream;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/ascaspai /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### SSL Certificate (Let's Encrypt)
```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

### Load Balancing (Multiple Instances)
```nginx
upstream ascaspai {
    server 127.0.0.1:5001;
    server 127.0.0.1:5002;
    server 127.0.0.1:5003;
    server 127.0.0.1:5004;
}
```

## Troubleshooting

### Common Issues

#### 1. Port Already in Use
```bash
# Find process using port 5000
sudo netstat -tlnp | grep :5000

# Kill process
sudo kill -9 <PID>
```

#### 2. Permission Denied
```bash
# Fix file permissions
sudo chown -R $USER:$USER /path/to/ascaspai
chmod +x app.py
```

#### 3. Module Import Errors
```bash
# Reinstall dependencies
pip uninstall -r requirements.txt -y
pip install -r requirements.txt
```

#### 4. TensorFlow Issues
```bash
# Install CPU-only version
pip uninstall tensorflow
pip install tensorflow-cpu
```

#### 5. Memory Issues
```bash
# Monitor memory usage
htop

# Increase swap space
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

### Logging

Enable comprehensive logging in `app.py`:
```python
import logging
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/app/logs/ascaspai.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)
```

### Health Checks
```python
# Add health check endpoint
import streamlit as st

def health_check():
    """Simple health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

# Add to your main app
if st.query_params.get("health") == "check":
    st.json(health_check())
    st.stop()
```

## Maintenance

### Regular Tasks

#### Daily
- Monitor application logs
- Check system resources
- Verify API endpoints

#### Weekly
- Update dependencies
- Run security scans
- Backup database

#### Monthly
- Update system packages
- Review performance metrics
- Update SSL certificates

### Backup Strategy

#### Database Backup
```bash
#!/bin/bash
# backup_db.sh

BACKUP_DIR="/backups/ascaspai"
DATE=$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p $BACKUP_DIR

# PostgreSQL backup
pg_dump -h localhost -U ascaspai_user ascaspai > $BACKUP_DIR/ascaspai_$DATE.sql

# Compress backup
gzip $BACKUP_DIR/ascaspai_$DATE.sql

# Keep only last 30 days
find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete
```

#### Application Backup
```bash
#!/bin/bash
# backup_app.sh

BACKUP_DIR="/backups/ascaspai"
APP_DIR="/opt/ascaspai"
DATE=$(date +%Y%m%d_%H%M%S)

# Backup application files
tar -czf $BACKUP_DIR/ascaspai_app_$DATE.tar.gz \
    --exclude='venv' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='.git' \
    $APP_DIR

# Keep only last 30 days
find $BACKUP_DIR -name "ascaspai_app_*.tar.gz" -mtime +30 -delete
```

### Updates

#### Application Updates
```bash
# Pull latest code
git pull origin main

# Update dependencies
pip install -r requirements.txt --upgrade

# Restart application
sudo systemctl restart ascaspai
```

#### System Updates
```bash
# Ubuntu/Debian
sudo apt update && sudo apt upgrade -y

# CentOS/RHEL
sudo yum update -y

# Reboot if kernel updated
sudo reboot
```

## Security Considerations

### Application Security
- Use strong secret keys
- Enable HTTPS in production
- Implement rate limiting
- Regular security updates
- Input validation and sanitization

### Infrastructure Security
- Firewall configuration
- Regular security patches
- Access control and authentication
- Network segmentation
- Intrusion detection

### API Security
- Secure API key storage
- Rate limiting for API calls
- Input validation
- Error handling without information disclosure

### Monitoring

#### Application Monitoring
```python
# Add performance monitoring
import time
import psutil

def monitor_performance():
    return {
        "cpu_percent": psutil.cpu_percent(),
        "memory_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage('/').percent,
        "timestamp": time.time()
    }
```

#### Log Analysis
```bash
# Monitor error logs
tail -f /app/logs/ascaspai.log | grep ERROR

# Monitor access patterns
sudo tail -f /var/log/nginx/access.log
```

### Performance Optimization

#### Caching
```python
# Add caching for expensive operations
import streamlit as st

@st.cache_data(ttl=3600)  # Cache for 1 hour
def expensive_computation(params):
    # Your expensive computation here
    return result
```

#### Database Optimization
```sql
-- Add indexes for frequently queried columns
CREATE INDEX idx_user_role ON users(role);
CREATE INDEX idx_prediction_date ON predictions(created_at);
```

## Support and Resources

### Documentation
- [ASCASPAI User Guide](./ASCASPAI_User_Guide.md)
- [Technical Architecture](./ASCASPAI_Technical_Architecture.md)
- [Quick Start Guide](./ASCASPAI_Quick_Start_Guide.md)

### Community
- GitHub Issues for bug reports
- Discussion forums for questions
- Contributing guidelines

### Professional Support
For enterprise deployments requiring professional support, consider:
- Consulting services for custom implementations
- Managed hosting solutions
- Training and support packages

---

This guide provides comprehensive instructions for self-hosting ASCASPAI. For additional support or custom deployment requirements, please refer to the project documentation or contact the development team.