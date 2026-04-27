import time

from pages.base_page import BasePage


class DashboardPage(BasePage):
    """Page object for Dashboards."""

    def navigate_to_dashboards(self):
        self.page.get_by_role("link", name="Dashboards").click()
        self.page.wait_for_load_state("networkidle")

    def create_dashboard(self, name: str):
        """Create a new empty dashboard with the given name."""
        self.page.get_by_role("button", name="New dashboard").click()
        self.page.get_by_placeholder("Name").fill(name)
        self.page.get_by_role("button", name="Save").click()
        self.page.wait_for_load_state("networkidle")

    def add_table_panel(self, str_name: str, sql_query: str = None):
        if sql_query is None:
            sql_query = f'SELECT * FROM "{str_name}"'

        # Click Add Panel button (may be "+" or labelled button)
        add_panel_btn = self.page.locator("//span[text()='Add Panel']")
        if add_panel_btn.is_visible():
            add_panel_btn.click()
        self.page.wait_for_load_state("networkidle")

        # Select chart type: Table
        chart_type = self.page.get_by_label("Chart Type")
        if chart_type.is_visible():
            chart_type.click()
            self.page.get_by_role("option", name="Table").click()
