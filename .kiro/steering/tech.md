---
inclusion: auto
---

# Technology Stack

## Core Technologies

- Python 3.9+ (3.10 recommended)
- Flask (web framework)
- SQLite with WAL mode (database)
- Playwright (browser automation for screenshots)
- Greenflare (site crawling)

## Key Libraries

- requests - HTTP client
- BeautifulSoup4 - HTML parsing
- Pillow - image processing
- OpenCV - computer vision (blur detection)
- scikit-image - image analysis
- numpy - numerical operations
- PyYAML - configuration management
- Flask-APScheduler - background task scheduling
- humanize - timestamp formatting

## Build & Development

### Local Setup
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
playwright install --with-deps chromium
python src/app.py
```

### Production Deployment
```bash
chmod +x start.sh
./start.sh
```

### Docker
```bash
docker-compose up -d
```

### Testing
```bash
python -m pytest tests/
```

## Configuration

- Main config: `config/config.yaml`
- Environment-aware: supports `config.production.yaml` override
- Database: `data/website_monitor.db` (auto-created)

## Common Commands

- Start app: `python src/app.py`
- CLI tool: `python main.py [command]`
- Run tests: `python -m pytest tests/`
- Install browsers: `playwright install --with-deps chromium`
