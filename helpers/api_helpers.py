import json
import os
import time
import requests
from config import BASE_URL, AUTH, ORG


def ingest_logs(str_name: str, records: list) -> requests.Response:
    print("stream_name ->", str_name)
    """Ingest a list of log records into a stream via the JSON ingestion API."""
    url = f"{BASE_URL}/api/{ORG}/{str_name}/_json"
    response = requests.post(url, auth=AUTH, json=records)
    time.sleep(4)
    print("response after injestion->", response.json())
    response.raise_for_status()
    return response


def search_logs(stream_name: str, sql: str = None, minutes_back: int = 15, size: int = 100) -> list:
    if sql is None:
        sql = f'SELECT * FROM "{stream_name}"'  # ← double quotes required
    print("sqparse->", sql)

    end_time = int(time.time() * 1_000_000)
    start_time = end_time - (minutes_back * 60 * 1_000_000)

    url = f'{BASE_URL}/api/{ORG}/_search?type=logs&stream_type=logs'  # ← stream_type added

    payload = {
        "query": {
            "sql": sql,
            "start_time": start_time,
            "end_time": end_time,
            "from": 0,
            "size": size,
        }
    }

    response = requests.post(url, auth=AUTH, json=payload)
    response.raise_for_status()
    return response.json().get("hits", [])


def wait_for_data(str_name: str, expected_count: int = 1, retries: int = 10, delay: int = 3) -> list:
    for attempt in range(retries):
        hits = search_logs(str_name)
        if len(hits) >= expected_count:
            return hits
        time.sleep(delay)
    raise TimeoutError(
        f"Expected at least {expected_count} records in '{str_name}' "
        f"after {retries * delay}s but found {len(hits)}."
    )


def unique_stream_name(prefix: str, Stream_Name=None, dashboard_name=None) -> str:
    """Generate a unique stream name using timestamp to avoid test collisions."""
    str_name = f"{prefix}_{int(time.time())}"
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
    if Stream_Name:
        full_data["stream_data"] = {"stream_name":str_name}
    elif dashboard_name:
        print("inside dashboard data ->", dashboard_name)
        full_data["dashboard_data"] = {"dashboard_name":str_name}

    # 4. Save the combined structure back to the file
    with open(file_path, 'w') as f:
        json.dump(full_data, f, indent=4)
    return str_name
