import json
import os
import string
import time
import random

import pytest
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page
from pages.login_page import LoginPage
from helpers.api_helpers import ingest_logs, unique_stream_name


# Browser
@pytest.fixture(scope="session")
def browser_instance():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=False)
        yield browser
        browser.close()

@pytest.fixture()
def auth_page(browser_instance: Browser) -> Page:
    context: BrowserContext = browser_instance.new_context(
        base_url="http://localhost:5080",
        ignore_https_errors=True
    )
    page: Page = context.new_page()
    login = LoginPage(page)
    login.login()
    yield page
    context.close()

# Module 1 Fixtures:
@pytest.fixture(scope="function")
def stream_name():
    """A unique stream name scoped to this test module."""
    return unique_stream_name("qa_logs",stream_name=True)


@pytest.fixture(scope="function")
def sample_logs():
    """The log records we will ingest and later verify."""
    return [
        {"level": "info",    "message": "User logged in",              "user_id": "u001"},
        {"level": "error",   "message": "Database connection failed",  "code": 500},
        {"level": "info",    "message": "Request completed",           "took_ms": 142},
        {"level": "warning", "message": "High memory usage detected",  "usage_pct": 87},
        {"level": "debug",   "message": "Cache miss for key orders",   "key": "orders"},
    ]


# Module 2 Fixtures:
@pytest.fixture(scope="function")
def stream_names():
    print("got call")
    # 1. Generate the random suffix
    ts = ''.join(random.choices(string.ascii_letters, k=5))

    # 2. Define the data structure
    data = {
        "source": f"qa_alert_src_{ts}",
        "destination": f"qa_alert_dest_{ts}",
        "template": f"qa_tmpl_{ts}",
        "destination_name": f"qa_dest_{ts}",
        "alert": f"qa_alert_{ts}",
    }

    # 3. Handle File & Directory Creation
    file_path = "./data/data.json"
    if os.path.exists(file_path):
        with open(file_path, 'r') as f:
            try:
                full_data = json.load(f)
            except json.JSONDecodeError:
                full_data = {"alert_data": {}, "stream_data": {}, "dashboard_data": {}}
    else:
        full_data = {"alert_data": {}, "stream_data": {}, "dashboard_data": {}}

    # 3. Update ONLY the alert_data section
    full_data["alert_data"] = data

    # 4. Save the combined structure back to the file
    with open(file_path, 'w') as f:
        json.dump(full_data, f, indent=4)

    return data


# @pytest.fixture(scope="function")
# def dashboard_stream():
#     print("inside dashboard_stream")
#     """Create a unique stream and pre-populate it with data."""
#     name = unique_stream_name("qa_dash", dashboard_name=True)
#     ingest_logs(name, [
#         {"level": "info",  "message": "Dashboard test record 1", "user_id": "u010"},
#         {"level": "error", "message": "Dashboard test record 2", "code": 503},
#         {"level": "info",  "message": "Dashboard test record 3", "user_id": "u011"},
#     ])
#     time.sleep(3)  # let OpenObserve index the data
#     return name


@pytest.fixture(scope="function")
def dashboard_name():
    return unique_stream_name("qa_dash", dashboard_name=True)
