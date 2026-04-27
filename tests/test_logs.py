import json

import requests
from helpers.api_helpers import search_logs, wait_for_data
from config import BASE_URL, AUTH, ORG


class TestLogIngestion:

    def test_ingest_returns_success_status_and_body_has_no_errors(self, stream_name, sample_logs):
        url = f"{BASE_URL}/api/{ORG}/{stream_name}/_json"
        response = requests.post(url, auth=AUTH, json=sample_logs)
        assert response.status_code == 200, (
            f"Expected 200 from ingestion API, got {response.status_code}: {response.text}"
        )

        body = response.json()
        print(body)
        for status in body.get("status", []):
            assert status.get("failed", 0) == 0, (
                f"Ingestion reported failed records: {status}"
            )


class TestLogSearch:
    with open("./data/data.json", 'r') as f:
        data = json.load(f)

    def test_search_returns_records(self, sample_logs):
        """The search API should return at least as many records as we ingested."""
        hits = wait_for_data(TestLogSearch.data["stream_data"]["stream_name"], expected_count=len(sample_logs))
        assert len(hits) >= len(sample_logs), (
            f"Expected >= {len(sample_logs)} records, got {len(hits)}"
        )

    def test_search_records_contain_expected_fields(self):
        """Every returned record must contain the 'level' and 'message' fields."""
        hits = search_logs(TestLogSearch.data["stream_data"]["stream_name"])
        for record in hits:
            assert "level" in record,   f"Record missing 'level' field: {record}"
            assert "message" in record, f"Record missing 'message' field: {record}"


    def test_search_error_level_record_exists(self):
        """There should be at least one record with level='error'."""
        sql = f'SELECT * FROM "{TestLogSearch.data["stream_data"]["stream_name"]}" WHERE level = \'error\''
        hits = search_logs(TestLogSearch.data["stream_data"]["stream_name"], sql=sql)
        assert len(hits) >= 1, "No error-level records found after ingestion."
        assert hits[0]["level"] == "error"

    def test_search_field_values_match_ingested_data(self):
        """
        The specific message 'Database connection failed' that was ingested
        must appear in the search results with the correct 'code' field value.
        """
        sql = f"SELECT * FROM \"{TestLogSearch.data["stream_data"]["stream_name"]}\" WHERE message = 'Database connection failed'"
        hits = search_logs(TestLogSearch.data["stream_data"]["stream_name"], sql=sql)
        assert len(hits) >= 1, "Record with message 'Database connection failed' not found."
        record = hits[0]
        assert record.get("code") == 500, (
            f"Expected code=500, got {record.get('code')}"
        )

    def test_search_sql_filter_by_level_info(self):
        """SQL WHERE filter should only return records with level='info'."""
        sql = f"SELECT * FROM \"{TestLogSearch.data["stream_data"]["stream_name"]}\" WHERE level = 'info'"
        hits = search_logs(TestLogSearch.data["stream_data"]["stream_name"], sql=sql)
        assert len(hits) >= 1, "No info-level records found."
        for record in hits:
            assert record["level"] == "info", (
                f"Expected level='info', got '{record['level']}'"
            )
