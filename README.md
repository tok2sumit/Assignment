# OpenObserve QA Test Suite

Automated test suite for OpenObserve covering 4 modules:

| Module | Feature | Framework |
|--------|---------|-----------|
| 1 | Log Ingestion & Search | pytest (Python) - API |
| 2 | Real-Time Alerts | Playwright (Python) - UI |
| 3 | Dashboards | Playwright (Python) - UI |
| 4 | Pipelines | Playwright (Python) - UI |

---

## Project Structure

```
OpenObserve Assignment/
├── config.py                   # Base URL, credentials, auth header
├── conftest.py                 # Shared Playwright fixtures (login, browser)
├── helpers/
│   └── api_helpers.py          # ingest_logs, search_logs, wait_for_data
├── pages/                      # Page Object Model
│   ├── base_page.py
│   ├── login_page.py
│   ├── alerts_page.py
│   ├── dashboard_page.py
│   └── pipeline_page.py
└── tests/
    ├── test_logs.py            # Module 1
    ├── test_alerts.py          # Module 2
    ├── test_dashboard.py       # Module 3
    └── test_pipeline.py        # Module 4
```

---

## Prerequisites

1. **OpenObserve running locally**
   ```
   http://localhost:5080
   Credentials: root@example.com / Complexpass#123
   ```
   See: https://openobserve.ai/docs/quickstart/

2. **Python 3.9+**

---

## Setup

```bash
# 1. Clone / enter the project directory
cd openobserve-qa

# 2. Install Python dependencies
pip install pytest requests playwright pytest-playwright

# 3. Install Playwright browsers
playwright install chromium
```

---

## Running Tests

### Run all tests
```bash
pytest tests/ -v
```

### Run only Module 1 (API tests, no browser needed)
```bash
pytest tests/test_logs.py -v
```

### Run only UI tests (Modules 2-4)
```bash
pytest tests/test_alerts.py tests/test_dashboard.py tests/test_pipeline.py -v
```

### Run with headed browser (see the browser in action)
```bash
pytest tests/ -v --headed
```

### Run with slow motion (easier to debug UI)
```bash
pytest tests/ -v --headed --slowmo=500
```

---

## Configuration

All settings are in `config.py`:

```python
BASE_URL = "http://localhost:5080"
EMAIL    = "root@example.com"
PASSWORD = "Complexpass#123"
ORG      = "default"
```

---

## Design Decisions

- **Page Object Model**: All UI interactions live in `pages/`. Tests only call page methods — no raw selectors in test files.
- **Unique stream names**: Every test run uses timestamp-suffixed stream names (`qa_logs_1234567890`) to avoid collisions between runs.
- **Smart waits**: `wait_for_data()` polls the search API in a loop instead of using `time.sleep()`. Playwright tests use `wait_for_load_state` and `wait_for_url` instead of fixed sleeps.
- **Independent tests**: Each module sets up its own data in fixtures — tests don't depend on each other.
- **Module scope fixtures**: Data ingestion happens once per module (not per test) to speed up the suite.

---

## Known Limitations

1. **Pipeline drag-and-drop**: The pipeline canvas uses a drag-and-drop interface that can be fragile across different screen sizes or browser versions. The `PipelinePage` makes a best-effort attempt using bounding box coordinates. If the pipeline test fails, run with `--headed` to visually debug the drag interaction.

2. **Alert timing**: The real-time alert pipeline is near-real-time (not instant). `wait_for_data()` retries up to 10 times with 5s delay (50s max). On a slow machine, you may need to increase `retries` in `test_alerts.py`.

3. **Selector sensitivity**: OpenObserve's UI uses dynamic class names in some places. If a UI update changes a selector, update the corresponding page object in `pages/`.

4. **Headless mode**: Tests run headless by default. Set `headless=False` in `conftest.py` or use `--headed` flag for visual debugging.
