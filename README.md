# Automated Website Monitoring System

A comprehensive, enterprise-grade solution for monitoring website uptime, performance, visual integrity, and SEO health.

## 🚀 Overview

This system provides a robust platform for continuous website monitoring. It goes beyond simple uptime checks by validating visual appearance (screenshots), detecting blurry images, analyzing SEO metadata, finding broken links, and tracking performance metrics over time.

Managed via a user-friendly Web Dashboard, it is designed for ease of use and reliability.

## ✨ Key Features

### 🖥️ Monitoring & Visual Integrity
- **Visual Regression Testing**: Captures screenshots and compares them against baselines to detect visual changes.
- **Blur Detection**: Automatically detects if website images or screenshots are blurry using Laplacian variance.
- **Content Change Detection**: Monitors HTML structure, text content, and meta tags for unauthorized or accidental changes.

### 🕷️ Deep Crawling (Greenflare Integration)
- **Broken Link Checker**: Crawls the entire site to identify broken internal and external links (404s, 500s).
- **Meta Tag Analysis**: Reports missing titles, descriptions, and keywords.
- **Crawl History**: Keeps a detailed history of crawl results for audit trails.

### ⚡ Performance & Reliability
- **Uptime Monitoring**: Checks if sites are online and responding within acceptable timeframes.
- **Performance Metrics**: Tracks response times and status codes.
- **Robust Scheduler**: Queue-based background processing that persists state across restarts and handles errors gracefully.

### 📊 Dashboard & Reporting
- **Interactive Web UI**: Built with Flask, offering real-time status updates, graphs, and management tools.
- **Comprehensive Reports**: Detailed views for crawl results, broken links, and check history.
- **Email Alerts**: Instant notifications when critical issues are detected.

## 🏗️ Project Structure

```
.
├── config/                 # Configuration files (YAML)
├── data/                   # Dynamic data (SQLite DB, logs, screenshots) - *Excluded from Git*
├── docs/                   # Documentation and guides
├── logs/                   # Application logs
├── scripts/                # Maintenance and utility scripts
├── src/                    # Source code
│   ├── app.py              # Flask Web Application entry point
│   ├── crawler_module.py   # Advanced crawling logic
│   ├── enhanced_scheduler.py # Robust background task scheduler
│   ├── website_manager_sqlite.py # Database management
│   └── ...
├── tests/                  # Test suite
├── Dockerfile              # Docker container definition
├── requirements.txt        # Python dependencies
└── start.sh                # Production startup script
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.9+
- Chrome/Chromium (for screenshots)
- SQLite3

### Option 1: Local Development

1.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    cd Website-Monitoring-System
    ```

2.  **Create a virtual environment**:
    ```bash
    python -m venv venv
    source venv/bin/activate  # Windows: venv\Scripts\activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Initialize the Database**:
    The system will automatically create `data/website_monitor.db` on first run.

5.  **Run the Application**:
    ```bash
    python src/app.py
    ```
    Access the dashboard at `http://localhost:5000`.

### Option 2: Production (Docker/Server)

The system includes a `start.sh` script for production environments.

1.  **Ensure permissions**:
    ```bash
    chmod +x start.sh
    ```

2.  **Run the startup script**:
    ```bash
    ./start.sh
    ```
    This sets up directories, permissions, initializes the database, and starts the Flask app.

## ⚙️ Configuration

The main configuration is located in `config/config.yaml`. Key settings include:
- **Monitoring Intervals**: How often to check sites.
- **Email Settings**: SMTP server details for alerts.
- **Thresholds**: Visual difference tolerance, blur detection sensitivity.

## 🗄️ Database

The project uses **SQLite** with Write-Ahead Logging (WAL) enabled for high concurrency and reliability.
- **Location**: `data/website_monitor.db`
- **Management**: Handled automatically by `src/website_manager_sqlite.py`.

## 🧪 Testing

To run the test suite:
```bash
python -m pytest tests/
```

## 📝 License

[Your License Here]
