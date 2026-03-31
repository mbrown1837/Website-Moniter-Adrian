## Goals
- Validate critical flows end-to-end without breaking files
- Cover unit, integration, and scheduler behaviors, including new SSL feature

## Coverage Plan
- Unit tests:
  - URL normalization (`normalize_url_input`) with domains, full URLs, case, ports, slashes
  - Queue deduplication in `WebsiteManagerSQLite.add_to_queue` (ensures pending/processing prevents duplicates)
  - QueueProcessor SSL branch: simulate HTTPS success, SSL error, connection error; verify alert trigger via stub
  - Health endpoints logic in `detailed_health_check` (filesystem checks, DB test flag handling)
- Integration tests (Flask test client):
  - `/website/add` minimal form adds site; asserts baseline+full checks are enqueued (patch queue processor)
  - `/website/<site_id>/manual_check` queues checks; verify response structure
  - `/ssl/check-all` enqueues SSL checks for all sites
  - `/health`, `/health/detailed`, `/health/ready` statuses
- Scheduler tests:
  - Enhanced Scheduler schedules per-site checks (with zero/one site)
  - SSL scheduling: when `ssl_check_enabled=True` and `ssl_check_interval_hours=X`, adds `ssl_checks` job; when disabled, logs appropriate message

## Test Structure
- Use `pytest` with `flask.testing` client
- Add `tests/` with:
  - `test_app_urls.py` (URL normalization)
  - `test_queue_dedup.py` (add_to_queue duplicate prevention)
  - `test_ssl_queue_processor.py` (SSL-only check behavior)
  - `test_endpoints.py` (add website, manual check, ssl check-all, health)
  - `test_scheduler.py` (enhanced scheduler and SSL schedule)
- Add `tests/fixtures/test_config.yaml` to point database to `tmp` directory; set defaults for SMTP and dashboard URL; avoid real email by stubbing alerter

## Fixtures and Isolation
- Pytest fixtures create a temporary data directory and SQLite DB; env overrides point to test DB
- Monkeypatch `send_ssl_alert` and `send_report` to capture calls instead of sending emails
- Monkeypatch `get_queue_processor` to a lightweight in-memory stub when needed

## Scripts
- Add `scripts/run_tests.py` to run pytest (or `python -m pytest -q`)
- Optional `pytest.ini` to configure log capture and test paths

## How to Run
- Install dev dependency `pytest` (local): `pip install pytest`
- Run: `python -m pytest -q`

## CI (Optional)
- Add GitHub Actions or Dokploy pipeline to run tests on push/deploy

On approval, I will add the tests and fixtures, wire stubs, and run the suite locally to produce a concise report of pass/fail with key logs.