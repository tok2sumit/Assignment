import json
import time
from pages.dashboard_page import DashboardPage

class TestDashboard:
    with open("./data/data.json", 'r') as f:
        data = json.load(f)

    def test_create_dashboard(self, auth_page, dashboard_name):
        """A new dashboard can be created and saved successfully."""
        print("inside test_create_dashboard")
        dash_page = DashboardPage(auth_page)
        dash_page.navigate_to_dashboards()
        dash_page.create_dashboard(dashboard_name)

        # After saving, the dashboard name should be visible on the page
        assert auth_page.get_by_text(dashboard_name).is_visible(), (
            f"Dashboard '{dashboard_name}' not visible after creation."
        )

    def test_add_panel_with_query(self, auth_page):
        """A panel can be added to the dashboard with a valid SQL query."""
        dash_page = DashboardPage(auth_page)

        # Navigate to the newly created dashboard (click its name in the list)
        dash_page.navigate_to_dashboards()
        auth_page.get_by_text(TestDashboard.data["dashboard_data"]["dashboard_name"]).click()
        auth_page.wait_for_load_state("networkidle")
        time.sleep(10)
        sql = f'SELECT * FROM "{TestDashboard.data["dashboard_data"]["dashboard_name"]}"'
        dash_page.add_table_panel(str_name=TestDashboard.data["dashboard_data"]["dashboard_name"], sql_query=sql)

        # Panel should be visible on the dashboard after being added
        panel = auth_page.locator(".panel, [class*='panel']").first
        assert panel.is_visible(), "Panel was not added to the dashboard."

    def test_panel_displays_data(self, auth_page):
        """The panel should show data rows — not be empty or show 'No data'."""
        dash_page = DashboardPage(auth_page)

        # Navigate to dashboard
        dash_page.navigate_to_dashboards()
        auth_page.get_by_text(dashboard_name).click()
        auth_page.wait_for_load_state("networkidle")

        # Give panel time to load data
        auth_page.wait_for_timeout(3000)

        has_data = dash_page.panel_has_data()
        assert has_data, (
            "Dashboard panel appears empty. Expected data from the ingested stream."
        )

    def test_save_dashboard(self, auth_page):
        """The dashboard can be saved without errors."""
        dash_page = DashboardPage(auth_page)

        dash_page.navigate_to_dashboards()
        auth_page.get_by_text(dashboard_name).click()
        auth_page.wait_for_load_state("networkidle")

        # This should not throw; no error toast should appear
        dash_page.save_dashboard()

        error_toast = auth_page.get_by_text("error", exact=False)
        assert not error_toast.is_visible(), (
            f"An error appeared after saving the dashboard: {error_toast.text_content()}"
        )
