import time
from playwright.sync_api import Page, expect

from pages.base_page import BasePage

def navigate_to_templates_or_destination_helper(page:Page, where_to_navigate) -> Page:
    page.get_by_role('button', name="New alert").click()
    page.wait_for_load_state("networkidle")
    with page.context.expect_page() as new_page_info:
        page.get_by_role('button', name="Add Destination").click()
    new_page = new_page_info.value
    new_page.wait_for_load_state()
    if where_to_navigate=="Templates":
        new_page.get_by_role("tab", name=where_to_navigate).click()
    else:
        new_page.get_by_role("button", name=where_to_navigate).click()
    new_page.wait_for_load_state("networkidle")
    # You can still use the original page
    # self.page.bring_to_front()
    return new_page

def navigate_to_templates_or_destination(page:Page, where_to_navigate) -> Page:
    page.get_by_role("link", name="Alerts").click()
    page.wait_for_load_state()
    if where_to_navigate == 'Templates':
        try:
            Create_Template = page.get_by_role('button',name='Create Template')
            Create_Template.wait_for(state="visible", timeout=5000)
            if Create_Template.is_visible():
                Create_Template.click()
                return page
        except:
            try:
                Create_Destination = page.get_by_role('button', name='Create Destination')
                Create_Destination.wait_for(state="visible", timeout=5000)
                if Create_Destination.is_visible():
                    Create_Destination.click()
                    page.get_by_role("tab", name=where_to_navigate).click()
                    page.get_by_role("button", name="New template").click()
                    page.wait_for_load_state("networkidle")
                    return page
            except:
                return navigate_to_templates_or_destination_helper(page, where_to_navigate)
    else:
        try:
            Create_Destination = page.get_by_role('button',name='Create Destination')
            Create_Destination.wait_for(state="visible", timeout=5000)
            if Create_Destination.is_visible():
                Create_Destination.click()
                page.get_by_role("button", name=where_to_navigate).click()
                return page
        except:
            try:
                Create_Destination = page.get_by_role('button', name='Create Destination')
                Create_Destination.wait_for(state="visible", timeout=5000)
                if Create_Destination.is_visible():
                    Create_Destination.click()
                    page.get_by_role("tab", name=where_to_navigate).click()
                    page.get_by_role("button", name="New template").click()
                    page.wait_for_load_state("networkidle")
                    return page
            except:
                return navigate_to_templates_or_destination_helper(page, where_to_navigate)


class TemplatePage(BasePage):
    """Page object for Alerts > Templates tab."""

    def navigate_to_templates(self) -> Page:
        return navigate_to_templates_or_destination(self.page, "Templates")

    def create_template(self, name: str, body: str, page):
        self.page = page
        try:
            self.page.get_by_role("button", name="New template").click()
            self.page.wait_for_load_state("networkidle")
        except:
            pass
        self.page.get_by_label("Name").fill(name)
        # Clear existing content in body editor and type new body
        body_editor = self.page.locator(".view-lines").first
        body_editor.click()
        self.page.keyboard.type(body)
        self.page.keyboard.press('Backspace')
        time.sleep(5)
        self.page.locator("//span[text()='Save']").click()
        self.page.wait_for_load_state("networkidle")

class DestinationPage(BasePage):
    def navigate_to_destinations(self) -> Page:
        return navigate_to_templates_or_destination(self.page, "New Destination")

    def create_stream_destination(
        self,
        name: str,
        destination_stream: str,
        template_name: str,
        auth_header_value: str,
        page:Page
    ):
        print("name ->", name)
        self.page = page
        self.page.get_by_role('heading',name='Custom Destination').click()
        self.page.get_by_label("Name").fill(name)
        url = f"http://localhost:5080/api/default/{destination_stream}/_json"
        self.page.get_by_label("URL").fill(url)
        method_select = self.page.get_by_label("Method")
        if method_select.is_visible():
            method_select.click()
            self.page.get_by_role("option", name="POST").click()

        # Select template
        self.page.get_by_label("Template").click()
        self.page.get_by_role("option", name=template_name).click()

        # Add Authorization header
        # self.page.get_by_role("textbox", name="Headers").click()
        header_key_input   = self.page.get_by_placeholder("Header").last
        header_value_input = self.page.get_by_placeholder("Value").last
        header_key_input.fill("Authorization")
        header_value_input.fill(auth_header_value)
        self.page.get_by_role("button", name="Save").click()
        time.sleep(2)
        self.page.wait_for_load_state("networkidle")


class AlertPage(BasePage):
    def navigate_to_alerts(self):
        self.page.get_by_role("link", name="Alerts").click()
        self.page.wait_for_load_state("networkidle")

    def create_realtime_alert(
            self,
            alert_name: str,
            stream_name: str,
            condition_column: str,
            condition_operator: str,
            condition_value: str,
            destination_name: str,
    ):
        # ── 2. Alert name ────────────────────────────────────────────────────
        self.page.get_by_role('button', name="New alert").click()
        self.page.wait_for_load_state("networkidle")
        self.page.get_by_placeholder("Alert name").click()
        self.page.get_by_placeholder("Alert name").fill(alert_name)
        self.page.locator("[data-test='add-alert-stream-type-select-dropdown']").click()
        self.page.get_by_role("option", name="logs").click()

        # 3. Select Stream Name
        self.page.locator("[data-test='add-alert-stream-name-select-dropdown']").fill(stream_name)
        self.page.get_by_role("option", name=stream_name).click()
        self.page.wait_for_load_state()

        # 4. Set Alert Type to 'Real-time'
        # Note: v0.8.0 distinguishes between Scheduled and Real-time here
        self.page.locator("//span[text()='Scheduled']").nth(0).click()
        self.page.get_by_role("option", name="Realtime").click()

        self.page.get_by_text("Condition", exact=True).first.click()

        # Example: Setting 'level' = 'error' (adjust based on your actual needs)
        # These are standard Quasar dropdowns
        self.page.get_by_placeholder('Column').click()
        self.page.get_by_role("option", name="level").click()

        self.page.get_by_placeholder('Value').fill('error')

        # 3. Select Destination
        # This is the dropdown seen in your image
        self.page.locator("[data-test='alert-destinations-select']").click()

        # Select the destination name from your data.json
        target_row = self.page.locator(".q-item").filter(has_text=destination_name)

        # 2. Click the checkbox inside that specific row
        target_row.locator(".q-checkbox").click()

        # 4. Save the Alert
        self.page.get_by_role("button", name="Save").click()

