## Objectives
- Achieve reliable, automated test coverage across critical old and new functionality.
- Ensure deterministic runs locally and in Dokploy CI by isolating external dependencies.

## Scope
- Components: config loader, env overrides, logger, path utilities, website/history managers (SQLite), crawler module (Greenflare wrapper), comparators/image processing, queue processor, enhanced scheduler (website + SSL checks), alerter/email, app routes (add/edit/remove, history, manual checks, health), report generator.

## Test Categories
- Unit tests
  - Config & env: load/merge, caching behavior, required fields validation
  - Path utils: resolve paths, web-accessible conversions
  - Logger: rotating file handler config
  - Website/History managers: CRUD, queue dedup, cleanup, JSON sync
  - Comparators: visual/SSIM thresholds (stub images)
  - Content retriever: retry logic, timeouts (mock session)
  - Alerter: subject/content creation, SMTP failure paths (mock send)
- Integration (Flask test client)
  - Add/Edit Website minimal forms, enqueue baseline+full, normalized URLs
  - Manual check endpoint, health endpoints (basic/detailed/ready)
  - Data file serving safety (path validation)
- Scheduler
  - Enhanced scheduler: per-site checks scheduled, reschedule single site
  - SSL scheduling: enable/disable, interval changes, enqueue across active sites
- End-to-End smoke
  - Add site → baseline+full queued → simulate queue processor loop (mock crawl) → alerter stubs invoked → history updated

## Fixtures & Isolation
- Test config: temp DB under `tests/tmp`, stub SMTP and dashboard URL
- Temp directories/DB cleanup hooks (Windows-safe) to avoid file locks
- Global monkeypatches for external services:
  - Email (`send_report`, `send_ssl_alert`) → capture calls
  - Network (`requests.Session`) → controlled responses/timeouts
  - Browser/snapshot dependencies → skip or stub where needed

## Mocking Strategy
- Use lightweight stubs for crawler outputs (pages_crawled, errors) without hitting network
- Use deterministic time-based functions (freeze or pass explicit timestamps) for scheduler tests

## Test Organization
- Migrate/repair legacy tests in batches with updated expectations and stubs
- Maintain the new focused suite for recently changed features
- Adopt pytest to simplify fixtures and mark slow/skipped tests

## Execution Scripts
- Keep `scripts/run_tests.py` for quick runs (focused suite)
- Add `pytest.ini` and CI job to run full suite with markers (`-m "not slow"` for default)

## Coverage & Reporting
- Measure coverage for core modules; target ≥75% on critical paths
- Output concise summary of pass/fail and key logs

## Deliverables
- Updated tests, fixtures, stubs, and runner
- CI-ready configuration for Dokploy/GitHub Actions
- Short test execution guide

## Risks & Mitigations
- Windows file locks: ensure proper DB closing and delayed cleanup
- External dependencies: strict mocks and skips for heavy modules

On approval, I will implement the fixtures, restore/refactor legacy tests with stubs, add pytest config, and run the suite, delivering a pass/fail report with coverage.