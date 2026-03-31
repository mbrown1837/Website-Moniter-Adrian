## Objectives
- Stop crashes by eliminating thread exhaustion and duplicate work
- Simplify onboarding: minimal Add Website form with smart defaults
- Normalize domain input (accept bare domains and auto-correct to canonical HTTPS URL)
- Standardize execution via centralized queue with strict deduplication
- Align local and Dokploy deployments under a consistent, bounded-worker server model

## Implementation Plan
### 1) UI Simplification
- Update `templates/website_form.html` to include only: `name`, `url`, `notification_emails`, `check_interval_minutes`
- Remove optional toggles; the system will auto-enable features

### 2) Server-Side Form Handling
- In `src/app.py` Add/Edit handlers:
  - Normalize URL: accept inputs like `example.com`, `www.example.com`, `http://example.com`, and convert to canonical `https://example.com`
  - Set automation flags on save: `auto_crawl_enabled = True`, `auto_visual_enabled = True`, `auto_blur_enabled = True`, `auto_performance_enabled = True`, `auto_full_check_enabled = True`
  - On add: enqueue baseline followed by full check (no ad hoc threads)

### 3) Centralize Background Work via Queue
- Replace direct `threading.Thread(...)` calls in `src/app.py` with `QueueProcessor.add_manual_check(site_id, 'baseline'/'full')`
- Sequence: baseline completes → enqueue full check; no extra watcher threads

### 4) Strict Deduplication
- In `src/website_manager_sqlite.py` queue methods:
  - Before enqueue, check for existing `pending/processing` item with same `(site_id, check_type)`; if present, return existing `queue_id`
- In routes, display existing queue status instead of creating duplicates

### 5) Scheduler Integration and Consolidation
- Prefer Enhanced Scheduler; ensure only one scheduler runs
- Scheduler enqueues checks into the queue instead of spawning threads directly

### 6) Threading and Server Model
- Dokploy and local: run via `gunicorn` with bounded workers (e.g., `-k gevent -w 2 --threads 4`)
- Avoid per-request threading in dev; mirror production worker settings locally

### 7) Bug Fixes and Hardening
- Health endpoints in `src/app.py`: fix undefined variables and invalid `os.path` calls
- Secret key: read from `WEBSITE_MONITOR_SECRET_KEY` env; stable across restarts
- Remove duplicate imports and standardize manager naming
- WebSocket server: guard start to avoid multiple threads

## Task List (Execution Order)
1. Simplify website form and remove toggles
2. Normalize URL input and enforce HTTPS canonicalization
3. Route add/edit actions to queue (baseline → full sequence)
4. Implement strict deduplication in queue and manager layer
5. Consolidate scheduler to Enhanced and route work via queue
6. Fix health endpoints and secret key management
7. Audit and remove duplicate imports; guard WebSocket server lifecycle
8. Align server run config for Dokploy and local
9. Validate: functional flows, dedup behavior, and thread stability; stress tests

## Validation
- Add a website with bare domain input; confirm normalization and baseline+full checks enqueue without duplicates
- Trigger manual checks rapidly; confirm dedup avoids extra load
- Observe logs for stable thread behavior; no `RuntimeError: can't start new thread`
- Verify health endpoints and session stability with env-managed secret key

If you approve, please turn off Plan Mode so I can implement these changes and verify end-to-end. I will proceed carefully to avoid breaking any files and provide a concise summary of outcomes once complete.