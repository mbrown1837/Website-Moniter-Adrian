# 🌐 Automated Website Monitoring System

<div align="center">

**A comprehensive, enterprise-grade solution for monitoring website uptime, performance, visual integrity, and SEO health.**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/flask-3.0+-green.svg)](https://flask.palletsprojects.com/)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[Features](#-key-features) • [Installation](#-installation--setup) • [Configuration](#-configuration) • [Deployment](#-deployment) • [Documentation](#-documentation)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [Architecture](#-architecture)
- [Installation & Setup](#-installation--setup)
- [Configuration](#-configuration)
- [Deployment](#-deployment)
- [Usage](#-usage)
- [API Documentation](#-api-documentation)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🚀 Overview

This system provides a robust platform for continuous website monitoring that goes beyond simple uptime checks. It validates visual appearance, detects blurry images, analyzes SEO metadata, finds broken links, and tracks performance metrics over time.

### Why This System?

- **🎯 Comprehensive Monitoring**: All-in-one solution for uptime, performance, visual, and SEO monitoring
- **🔄 Automated Checks**: Scheduled monitoring with intelligent retry logic
- **📊 Real-time Dashboard**: Beautiful web interface with live updates
- **📧 Smart Alerts**: Email notifications for critical issues
- **🐳 Docker Ready**: Easy deployment with Docker and Dokploy
- **💾 Persistent State**: SQLite database with WAL mode for reliability
- **🔧 Highly Configurable**: YAML-based configuration with environment variable support

---

## ✨ Key Features

### 🖥️ Visual Monitoring & Integrity

#### **Visual Regression Testing**
- Captures full-page screenshots using Playwright
- Compares against baseline images to detect visual changes
- Configurable similarity thresholds
- Automatic baseline management

#### **Blur Detection**
- Analyzes images using Laplacian variance algorithm
- Detects blurry screenshots and website images
- Configurable sensitivity thresholds
- Email alerts for blurry content

#### **Content Change Detection**
- Monitors HTML structure and text content
- Tracks meta tags (title, description, keywords)
- Detects unauthorized or accidental changes
- Historical comparison with previous versions

### 🕷️ Deep Crawling & SEO Analysis

#### **Broken Link Checker**
- Crawls entire site to identify broken links
- Checks both internal and external links
- Reports 404s, 500s, and timeout errors
- Respects robots.txt (configurable)

#### **Meta Tag Analysis**
- Validates presence of essential meta tags
- Reports missing titles, descriptions, keywords
- Checks Open Graph and Twitter Card tags
- SEO health scoring

#### **Crawl History**
- Detailed audit trail of all crawls
- Historical comparison of crawl results
- Export functionality for reports

### ⚡ Performance & Reliability

#### **Uptime Monitoring**
- Real-time availability checks
- Response time tracking
- Status code monitoring
- SSL certificate validation

#### **Performance Metrics**
- Google PageSpeed integration
- Response time analysis
- Performance score tracking
- Historical performance data

#### **Robust Scheduler**
- Queue-based background processing
- Persistent state across restarts
- Intelligent retry logic with exponential backoff
- Concurrent check processing (configurable)
- Manual check queue support

### 📊 Dashboard & Reporting

#### **Interactive Web UI**
- Built with Flask and modern JavaScript
- Real-time status updates via WebSocket
- Responsive design for mobile/tablet
- Dark mode support

#### **Comprehensive Reports**
- Visual comparison reports with side-by-side images
- Broken link reports with detailed error information
- Performance trend charts
- Export to CSV/JSON

#### **Email Alerts**
- Instant notifications for critical issues
- Configurable alert thresholds
- HTML email templates with inline images
- Multiple recipient support

---

## 🏗️ Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                     Web Dashboard (Flask)                    │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Index   │  │ Settings │  │ History  │  │  Reports │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Enhanced Scheduler                         │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  • Persistent queue (SQLite)                         │  │
│  │  • Concurrent processing (8 workers)                 │  │
│  │  • Retry logic with exponential backoff             │  │
│  │  • State management across restarts                 │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Check Modules                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Visual  │  │  Crawler │  │   Blur   │  │Performance│   │
│  │  Check   │  │  Module  │  │ Detector │  │  Checker  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Data Layer                                │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  SQLite Database (WAL mode)                          │  │
│  │  • Websites table                                    │  │
│  │  • Check history                                     │  │
│  │  • Crawl results                                     │  │
│  │  • Scheduler state                                   │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Project Structure

```
.
├── config/                      # Configuration files
│   ├── config.yaml              # Development configuration
│   ├── config.production.yaml   # Production configuration
│   └── invalid_config.yaml      # Test configuration
│
├── data/                        # Dynamic data (excluded from Git)
│   ├── website_monitor.db       # SQLite database
│   ├── monitoring.log           # Application logs
│   ├── scheduler_state.json     # Scheduler persistence
│   └── snapshots/               # Screenshot storage
│       └── [website_id]/
│           ├── baseline/        # Baseline images
│           ├── visual/          # Visual check images
│           └── blur_images/     # Blur detection images
│
├── docs/                        # Documentation
│   ├── deployment/              # Deployment guides
│   │   ├── DOKPLOY_DEPLOYMENT_GUIDE.md
│   │   ├── COOLIFY_DEPLOYMENT.md
│   │   └── EMAIL_CONFIGURATION_GUIDE.md
│   ├── guides/                  # User guides
│   │   ├── BULK_IMPORT_GUIDE.md
│   │   ├── MANUAL_CHECKS_GUIDE.md
│   │   └── ENVIRONMENT_SETUP_GUIDE.md
│   └── analysis/                # Technical analysis
│
├── scripts/                     # Utility scripts
│   ├── bulk_website_import.py   # Bulk import websites
│   ├── test_email.py            # Test email configuration
│   └── verify_env.py            # Verify environment setup
│
├── src/                         # Source code
│   ├── app.py                   # Flask application entry point
│   ├── config_loader.py         # Configuration management
│   ├── env_config.py            # Environment variable handling
│   ├── enhanced_scheduler.py    # Background task scheduler
│   ├── website_manager_sqlite.py # Website database management
│   ├── history_manager_sqlite.py # Check history management
│   ├── crawler_module.py        # Web crawling logic
│   ├── visual_change_detector.py # Visual comparison
│   ├── blur_detector.py         # Blur detection
│   ├── performance_checker.py   # Performance monitoring
│   ├── alerter.py               # Email notification system
│   ├── queue_processor.py       # Manual check queue
│   └── ...
│
├── templates/                   # HTML templates
│   ├── index.html               # Dashboard
│   ├── settings.html            # Settings page
│   ├── history.html             # Check history
│   └── ...
│
├── static/                      # Static assets
│   ├── css/                     # Stylesheets
│   ├── js/                      # JavaScript
│   └── images/                  # Images
│
├── tests/                       # Test suite
│   ├── test_config_loader.py
│   ├── test_website_manager.py
│   └── ...
│
├── Dockerfile                   # Docker container definition
├── docker-compose.yml           # Docker Compose configuration
├── dokploy.yml                  # Dokploy deployment config
├── requirements.txt             # Python dependencies
├── requirements.production.txt  # Production dependencies
├── main.py                      # CLI entry point
└── README.md                    # This file
```

---

## 🛠️ Installation & Setup

### Prerequisites

- **Python**: 3.11 or higher
- **Browser**: Chrome/Chromium (for Playwright screenshots)
- **Database**: SQLite 3.35+ (with WAL support)
- **OS**: Linux, macOS, or Windows

### Option 1: Local Development

#### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/website-monitoring-system.git
cd website-monitoring-system
```

#### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/macOS:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

#### 3. Install Dependencies

```bash
# Install Python packages
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
playwright install-deps chromium
```

#### 4. Configure Environment

Create a `.env` file in the project root:

```env
# Flask & Security
FLASK_ENV=development
SECRET_KEY=your-secret-key-here

# Application Settings
DASHBOARD_URL=http://localhost:5001
PORT=5001
LOG_LEVEL=DEBUG

# Database
DATABASE_URL=sqlite:///data/website_monitor.db

# SMTP Configuration
SMTP_SERVER=mail.example.com
SMTP_PORT=587
SMTP_USE_TLS=true
SMTP_USERNAME=your-email@example.com
SMTP_PASSWORD=your-password
NOTIFICATION_EMAIL_FROM=your-email@example.com
NOTIFICATION_EMAIL_TO=recipient@example.com

# Google PageSpeed API (Optional)
GOOGLE_PAGESPEED_API_KEY=your-api-key
```

#### 5. Initialize Database

The database will be created automatically on first run:

```bash
python src/app.py
```

#### 6. Access Dashboard

Open your browser and navigate to:
```
http://localhost:5001
```

### Option 2: Docker Development

#### 1. Build Docker Image

```bash
docker build -t website-monitor .
```

#### 2. Run Container

```bash
docker run -d \
  --name website-monitor \
  -p 5001:5001 \
  -v $(pwd)/data:/app/data \
  -e FLASK_ENV=production \
  -e SMTP_SERVER=mail.example.com \
  -e SMTP_USERNAME=your-email@example.com \
  -e SMTP_PASSWORD=your-password \
  website-monitor
```

#### 3. Using Docker Compose

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

---

## ⚙️ Configuration

### Configuration Files

The system uses YAML configuration files with environment variable override support:

- **`config/config.yaml`**: Development configuration
- **`config/config.production.yaml`**: Production configuration

### Environment Detection

The system automatically detects the environment:

1. **Docker Environment**: Detected by `/.dockerenv` file → Uses `config.production.yaml`
2. **FLASK_ENV Variable**: Set to `production`, `staging`, or `development`
3. **Default**: Uses `config.yaml` (development)

### Configuration Priority

Configuration values are loaded in this order (later overrides earlier):

1. **YAML Config File** (base configuration)
2. **Environment Variables** (overrides YAML)

### Key Configuration Sections

#### General Settings

```yaml
log_level: INFO                              # Logging level (DEBUG, INFO, WARNING, ERROR)
default_monitoring_interval_minutes: 1440    # Default check interval (24 hours)
max_concurrent_site_checks: 8                # Concurrent check workers
```

#### SMTP Configuration

```yaml
smtp_server: mail.example.com
smtp_port: 587                               # Use 587 for TLS, 465 for SSL
smtp_username: your-email@example.com
smtp_password: your-password
smtp_use_tls: true                           # Use STARTTLS (recommended)
smtp_use_ssl: false                          # Use SSL/TLS (legacy)
notification_email_from: noreply@example.com
notification_email_to: admin@example.com
```

#### Visual Monitoring

```yaml
playwright_browser_type: chromium            # Browser: chromium, firefox, webkit
playwright_headless_mode: true               # Run browser in headless mode
playwright_render_delay_ms: 3000             # Wait time for page rendering
playwright_navigation_timeout_ms: 60000      # Page load timeout
visual_change_alert_threshold_percent: 5.0   # Visual difference threshold (%)
```

#### Blur Detection

```yaml
blur_detection_threshold: 85                 # Laplacian variance threshold
blur_detection_percentage_threshold: 15      # % of blurry pixels to trigger alert
blur_detection_min_image_size: 100           # Minimum image size to analyze
blur_detection_timeout: 30                   # Analysis timeout (seconds)
```

#### Crawler Settings

```yaml
crawler_max_depth: 2                         # Maximum crawl depth
crawler_respect_robots: false                # Respect robots.txt
crawler_check_external_links: true           # Check external links
crawler_user_agent: SiteMonitor Bot          # User agent string
```

#### Performance Monitoring

```yaml
google_pagespeed_api_key: your-api-key       # Google PageSpeed API key
```

### Environment Variables

All configuration values can be overridden using environment variables with the `WEBSITE_MONITOR_` prefix:

```bash
# SMTP Configuration
export WEBSITE_MONITOR_SMTP_SERVER=mail.example.com
export WEBSITE_MONITOR_SMTP_PORT=587
export WEBSITE_MONITOR_SMTP_USERNAME=your-email@example.com
export WEBSITE_MONITOR_SMTP_PASSWORD=your-password

# Or without prefix (fallback support)
export SMTP_SERVER=mail.example.com
export SMTP_PORT=587
export SMTP_USERNAME=your-email@example.com
export SMTP_PASSWORD=your-password
```

**Note**: The system supports both prefixed (`WEBSITE_MONITOR_*`) and non-prefixed environment variables for backward compatibility.

---

## 🚀 Deployment

### Dokploy Deployment (Recommended)

Dokploy is a self-hosted PaaS that makes deployment simple and automated.

#### Prerequisites

- Dokploy installed on your server
- GitHub/GitLab repository connected
- Domain name (optional, but recommended)

#### Step 1: Create Application

1. Open Dokploy dashboard
2. Click "Create Application"
3. Select "Docker Compose" type
4. Connect your repository

#### Step 2: Configure Deployment

Use the provided `dokploy.yml` file:

```yaml
version: '3.8'

services:
  website-monitor:
    build:
      context: .
      dockerfile: Dockerfile
    restart: unless-stopped
    ports:
      - "5001:5001"
    volumes:
      - website-monitor-data:/app/data
    shm_size: '2gb'

volumes:
  website-monitor-data:
```

#### Step 3: Set Environment Variables (Optional)

In Dokploy UI, you can optionally set environment variables:

```env
DASHBOARD_URL=https://monitor.yourdomain.com
FLASK_ENV=production
SECRET_KEY=your-secret-key

# SMTP settings (optional - already in config.production.yaml)
SMTP_SERVER=mail.example.com
SMTP_USERNAME=your-email@example.com
SMTP_PASSWORD=your-password
```

**Note**: SMTP credentials are already configured in `config/config.production.yaml`, so environment variables are optional unless you want to override them.

#### Step 4: Configure Domain (Optional)

1. Go to "Domains" tab in Dokploy
2. Add your domain: `monitor.yourdomain.com`
3. Traefik will automatically generate SSL certificate

#### Step 5: Deploy

1. Click "Deploy" button
2. Monitor deployment logs
3. Wait for health check to pass
4. Access your dashboard at configured domain

#### Verification

After deployment:

1. Visit `https://monitor.yourdomain.com/settings`
2. Verify SMTP credentials are populated
3. Click "Send Test Email" to verify email configuration
4. Add a website to test monitoring

### Docker Deployment

#### Using Docker Compose

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f website-monitor

# Stop services
docker-compose down

# Restart services
docker-compose restart
```

#### Manual Docker Commands

```bash
# Build image
docker build -t website-monitor:latest .

# Run container
docker run -d \
  --name website-monitor \
  --restart unless-stopped \
  -p 5001:5001 \
  -v website-monitor-data:/app/data \
  --shm-size=2gb \
  -e FLASK_ENV=production \
  website-monitor:latest

# View logs
docker logs -f website-monitor

# Stop container
docker stop website-monitor

# Remove container
docker rm website-monitor
```

### Traditional Server Deployment

#### Using systemd Service

Create `/etc/systemd/system/website-monitor.service`:

```ini
[Unit]
Description=Website Monitoring System
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/website-monitor
Environment="PATH=/opt/website-monitor/venv/bin"
ExecStart=/opt/website-monitor/venv/bin/python src/app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl daemon-reload
sudo systemctl enable website-monitor
sudo systemctl start website-monitor
sudo systemctl status website-monitor
```

---

## 📖 Usage

### Adding Websites

#### Via Web Dashboard

1. Navigate to dashboard home
2. Click "Add Website" button
3. Fill in details:
   - **Name**: Friendly name for the website
   - **URL**: Full URL (e.g., `https://example.com`)
   - **Check Interval**: How often to check (in minutes)
   - **Notification Emails**: Comma-separated email addresses
4. Click "Save"

The system will automatically:
- Create baseline screenshots
- Perform initial full check
- Schedule recurring checks

#### Via Bulk Import

Use the bulk import script for adding multiple websites:

```bash
# Create CSV file (websites.csv)
# Format: name,url,check_interval_minutes,notification_emails
Example Site,https://example.com,1440,admin@example.com
Another Site,https://another.com,720,admin@example.com;dev@example.com

# Import
python scripts/bulk_website_import.py websites.csv
```

### Manual Checks

#### Via Web Dashboard

1. Go to website details page
2. Click check type button:
   - **Full Check**: All checks (visual, crawler, blur, performance)
   - **Visual Check**: Screenshot and comparison only
   - **Crawler Check**: Broken links and SEO only
   - **Blur Check**: Image blur detection only
   - **Performance Check**: PageSpeed analysis only
   - **Baseline**: Set new baseline screenshot

#### Via CLI

```bash
# Full check for specific website
python main.py check <website-id> --type full

# Visual check only
python main.py check <website-id> --type visual

# Crawler check only
python main.py check <website-id> --type crawler
```

### Viewing Results

#### Dashboard Overview

- **Active Sites**: Number of monitored websites
- **Sites with Issues**: Websites with detected problems
- **Last Check Time**: Most recent check timestamp
- **SSL Status**: SSL certificate validation status

#### Website Details

Click on any website to view:
- **Check History**: Timeline of all checks
- **Visual Comparisons**: Side-by-side screenshot comparisons
- **Broken Links**: List of broken links with error details
- **Performance Metrics**: PageSpeed scores and trends
- **Blur Detection**: Blurry images found

#### Reports

Access detailed reports:
- **Visual Change Report**: Screenshot comparisons with diff highlighting
- **Crawler Report**: Broken links, missing meta tags, SEO issues
- **Performance Report**: Historical performance trends
- **Blur Detection Report**: Blurry images with scores

### Email Notifications

Email alerts are sent automatically when:
- Website becomes unavailable (uptime check fails)
- Visual changes exceed threshold
- Broken links are detected
- Blurry images are found
- SSL certificate issues detected
- Performance degrades significantly

Configure email settings in Settings page or `config.production.yaml`.

---

## 🔧 API Documentation

### REST API Endpoints

#### Websites

```http
GET /api/websites
```
List all monitored websites.

```http
GET /api/websites/<website_id>
```
Get details for specific website.

```http
POST /api/websites
```
Add new website.

Request body:
```json
{
  "name": "Example Site",
  "url": "https://example.com",
  "check_interval_minutes": 1440,
  "notification_emails": ["admin@example.com"]
}
```

```http
PUT /api/websites/<website_id>
```
Update website configuration.

```http
DELETE /api/websites/<website_id>
```
Remove website from monitoring.

#### Manual Checks

```http
POST /api/check/<website_id>
```
Trigger manual check.

Request body:
```json
{
  "check_type": "full"  // full, visual, crawler, blur, performance, baseline
}
```

#### Check History

```http
GET /api/history/<website_id>
```
Get check history for website.

Query parameters:
- `limit`: Number of results (default: 50)
- `status`: Filter by status (e.g., "OK", "FAILED")
- `check_type`: Filter by check type

#### Scheduler Status

```http
GET /api/scheduler/status
```
Get scheduler status and statistics.

```http
POST /api/scheduler/reschedule
```
Force reschedule all websites.

---

## 🐛 Troubleshooting

### Common Issues

#### SMTP Credentials Not Showing in Settings

**Symptom**: Settings page shows empty SMTP fields after deployment.

**Solution**: This was a configuration cache issue that has been fixed. Ensure you're using the latest version:

```bash
git pull origin main
```

The fix includes:
- Updated `src/config_loader.py` to properly load environment-specific configs
- Added fallback support for non-prefixed environment variables
- Fixed cache logic for production configuration

#### Scheduler Not Running Checks

**Symptom**: Websites are not being checked automatically.

**Solutions**:

1. Check scheduler status:
```bash
# Via API
curl http://localhost:5001/api/scheduler/status

# Via logs
docker logs website-monitor | grep -i scheduler
```

2. Force reschedule:
```bash
# Via dashboard: Settings → Clear Scheduler Tasks
# Via API:
curl -X POST http://localhost:5001/api/scheduler/reschedule
```

3. Check database lock:
```bash
# Remove lock file if stuck
rm data/scheduler.lock
```

#### Playwright/Screenshot Issues

**Symptom**: Screenshots fail or show blank pages.

**Solutions**:

1. Increase render delay:
```yaml
playwright_render_delay_ms: 5000  # Increase to 5 seconds
```

2. Check browser installation:
```bash
playwright install chromium
playwright install-deps chromium
```

3. Increase shared memory (Docker):
```yaml
shm_size: '2gb'  # In docker-compose.yml
```

#### Email Notifications Not Sending

**Symptom**: No email alerts received.

**Solutions**:

1. Test SMTP configuration:
```bash
python scripts/test_email.py
```

2. Check SMTP settings:
   - Verify credentials in `config/config.production.yaml`
   - Ensure correct port (587 for TLS, 465 for SSL)
   - Check firewall allows outbound SMTP

3. View email logs:
```bash
docker logs website-monitor | grep -i smtp
```

#### High Memory Usage

**Symptom**: Container uses excessive memory.

**Solutions**:

1. Reduce concurrent checks:
```yaml
max_concurrent_site_checks: 4  # Reduce from 8
```

2. Increase check intervals:
```yaml
default_monitoring_interval_minutes: 2880  # Check every 48 hours
```

3. Clean up old snapshots:
```bash
python scripts/cleanup_old_snapshots.py --days 30
```

### Debug Mode

Enable debug logging:

```bash
# Via environment variable
export LOG_LEVEL=DEBUG

# Via config file
log_level: DEBUG
```

View detailed logs:

```bash
# Docker
docker logs -f website-monitor

# Local
tail -f data/monitoring.log
```

### Getting Help

If you encounter issues:

1. Check the [documentation](docs/)
2. Search [existing issues](https://github.com/yourusername/website-monitoring-system/issues)
3. Create a [new issue](https://github.com/yourusername/website-monitoring-system/issues/new) with:
   - System information (OS, Python version, Docker version)
   - Configuration (sanitized, no passwords)
   - Error logs
   - Steps to reproduce

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

### Development Setup

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Run tests: `python -m pytest tests/`
5. Commit changes: `git commit -m 'Add amazing feature'`
6. Push to branch: `git push origin feature/amazing-feature`
7. Open a Pull Request

### Code Style

- Follow PEP 8 guidelines
- Use type hints where appropriate
- Add docstrings to functions and classes
- Write unit tests for new features

### Testing

```bash
# Run all tests
python -m pytest tests/

# Run specific test file
python -m pytest tests/test_config_loader.py

# Run with coverage
python -m pytest --cov=src tests/
```

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [Flask](https://flask.palletsprojects.com/) - Web framework
- [Playwright](https://playwright.dev/) - Browser automation
- [SQLite](https://www.sqlite.org/) - Database
- [Dokploy](https://dokploy.com/) - Deployment platform
- [Greenflare](https://github.com/beb7/greenflare-core) - SEO crawler

---

## 📞 Support

For support and questions:

- 📧 Email: support@example.com
- 💬 Discord: [Join our server](https://discord.gg/example)
- 📖 Documentation: [docs/](docs/)
- 🐛 Issues: [GitHub Issues](https://github.com/yourusername/website-monitoring-system/issues)

---

<div align="center">

**Made with ❤️ by [Your Name](https://github.com/yourusername)**

[⬆ Back to Top](#-automated-website-monitoring-system)

</div>
