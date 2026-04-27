"""
Module 2: Alerts - Real-Time Alert with Stream Destination (UI Test - Playwright)

Flow:
    1. Create a Template (JSON body that gets posted when alert fires).
    2. Create a Custom Destination pointing to a destination stream's ingestion API.
    3. Create a Real-Time Alert on a source stream with condition level = 'error'.
    4. Ingest a log record matching the condition into the source stream.
    5. Wait for the alert pipeline to process (~30s max).
    6. Assert the destination stream received the alert data with expected fields.
"""
import json
import time
from pages.alerts_page import TemplatePage, DestinationPage, AlertPage
from helpers.api_helpers import ingest_logs, wait_for_data
from config import BASIC_AUTH_HEADER


class TestAlerts:
    with open("./data/data.json", 'r') as f:
        data = json.load(f)

    def test_create_template(self, auth_page, stream_names):
        """Create an alert template with a valid JSON array body."""
        tmpl_page = TemplatePage(auth_page)
        new_page = tmpl_page.navigate_to_templates()

        template_body = """[
  {
    "alert_name": "{alert_name}",
    "org_name": "{org_name}",
    "stream_name": "{stream_name}",
    "alert_type": "{alert_type}",
    "timestamp": "{timestamp}"
  }
]"""
        tmpl_page.create_template(
            name=stream_names["template"],
            body=template_body,page=new_page)

        # Verify template appears in the list
        assert new_page.get_by_text(stream_names["template"]).is_visible(), (
            f"Template '{stream_names['template']}' not found in template list after creation."
        )

    def test_create_destination(self, auth_page):
        """Create a Custom HTTP destination pointing to the destination stream."""
        dest_page = DestinationPage(auth_page)
        new_page = dest_page.navigate_to_destinations()

        dest_page.create_stream_destination(
            name=TestAlerts.data["alert_data"]["destination_name"],
            destination_stream=TestAlerts.data["alert_data"]["destination"],
            template_name=TestAlerts.data["alert_data"]["template"],
            auth_header_value=BASIC_AUTH_HEADER, page=new_page
        )

        assert new_page.get_by_text(TestAlerts.data["alert_data"]["destination_name"]).is_visible(), (
            f"Destination '{TestAlerts.data["alert_data"]['destination_name']}' not found after creation."
        )

    def test_create_realtime_alert(self, auth_page):
        """Create a real-time alert on source stream with condition level = 'error'."""
        alert_page = AlertPage(auth_page)
        alert_page.navigate_to_alerts()

        alert_page.create_realtime_alert(
            alert_name=TestAlerts.data["alert_data"]["alert"],
            stream_name=TestAlerts.data["stream_data"]["stream_name"],
            condition_column="level",
            condition_operator="=",
            condition_value="error",
            destination_name=TestAlerts.data["alert_data"]["destination_name"],
        )
        time.sleep(4)
        assert auth_page.get_by_text(TestAlerts.data["alert_data"]["alert"]).is_visible(), (
            f"Alert '{TestAlerts.data["alert_data"]["alert"]}' not found after creation."
        )

    def test_alert_fires_and_data_appears_in_destination_stream(self, auth_page):
        """
        Ingest a log with level='error' into the source stream.
        Wait for the alert to process and verify data lands in the destination stream.
        """
        # Ingest a log that matches the alert condition
        ingest_logs(TestAlerts.data["stream_data"]["stream_name"], [
            {"level": "error", "message": "Alert trigger test", "source": "qa_test"}
        ])

        # The alert pipeline is near-real-time, not instant — poll with retries
        hits = wait_for_data(
            TestAlerts.data["alert_data"]["destination_name"],
            expected_count=1,
            retries=10,
            delay=5,
        )

        assert len(hits) >= 1, (
            f"Expected alert data in destination stream '{TestAlerts.data["alert_data"]["destination"]}', "
            f"but found {len(hits)} records."
        )

    def test_destination_stream_has_expected_alert_fields(self):
        """
        The alert data in the destination stream should contain
        fields defined in the template: alert_name, org_name, stream_name, alert_type.
        """
        from helpers.api_helpers import search_logs
        hits = search_logs(TestAlerts.data["alert_data"]["destination"])

        assert len(hits) >= 1, "No alert records found in destination stream."
        record = hits[0]

        for field in ("alert_name", "org_name", "stream_name", "alert_type"):
            assert field in record, (
                f"Expected field '{field}' in alert record but got: {list(record.keys())}"
            )

        assert record["alert_name"] == TestAlerts.data["alert_data"]["alert"], (
            f"alert_name mismatch: expected '{TestAlerts.data["alert_data"]['alert']}', got '{record['alert_name']}'"
        )
