---
inclusion: auto
---

# Project Structure

## Directory Organization

```
.
├── config/              # YAML configuration files
├── data/                # Runtime data (gitignored)
│   ├── website_monitor.db
│   ├── snapshots/
│   └── scheduler_state.json
├── docs/                # Documentation and guides
│   ├── analysis/
│   ├── deployment/
│   ├── fixes/
│   └── guides/
├── scripts/             # Utility and maintenance scripts
├── src/                 # Source code
│   ├── static/          # CSS and static assets
│   ├── templates/       # Jinja2 HTML templates
│   └── *.py             # Application modules
├── main.py              # CLI entry point
├── requirements.txt     # Python dependencies
├── Dockerfile           # Container definition
└── start.sh             # Production startup script
```

## Source Code Organization (`src/`)

### Core Application
- `app.py` - Flask web application and routes
- `cli.py` - Command-line interface

### Monitoring Components
- `scheduler.py` - Basic scheduling logic
- `enhanced_scheduler.py` - Robust scheduler with state persistence
- `queue_processor.py` - Background task queue processing
- `snapshot_tool.py` - Screenshot capture via Playwright
- `crawler_module.py` - Site crawling and link checking
- `blur_detector.py` - Image blur detection
- `performance_checker.py` - Performance metrics
- `visual_change_detector.py` - Visual regression detection

### Data Management
- `website_manager_sqlite.py` - Website CRUD operations
- `history_manager_sqlite.py` - Check history tracking
- `scheduler_db.py` - Scheduler state persistence

### Utilities
- `config_loader.py` - Configuration management
- `logger_setup.py` - Logging configuration
- `path_utils.py` - Path resolution helpers
- `alerter.py` - Email notification system
- `comparators.py` - Content comparison logic
- `report_generator.py` - Report formatting

## Key Patterns

### Database Access
All database operations go through manager classes (`WebsiteManager`, `HistoryManager`) - never direct SQL in routes.

### Path Resolution
Use `path_utils.py` helpers for cross-environment path handling. Data files live in `data/` directory.

### Configuration
Load via `get_config()` from `config_loader.py`. Supports environment-specific overrides.

### Logging
Initialize with `setup_logging()` from `logger_setup.py`. Use module-level logger instances.

### Background Tasks
Queue-based processing via `queue_processor.py` for manual checks. Scheduled checks via `enhanced_scheduler.py`.
