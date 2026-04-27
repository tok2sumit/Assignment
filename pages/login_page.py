from playwright.sync_api import Page
from pages.base_page import BasePage


class LoginPage(BasePage):
    """Handles logging into OpenObserve."""

    URL = "http://localhost:5080"

    def __init__(self, page: Page):
        super().__init__(page)
        self.email_input    = page.get_by_label("Email")
        self.password_input = page.get_by_label("Password")
        self.login_button   = page.get_by_role("button", name="Login")

    def goto(self):
        self.page.goto(self.URL)

    def login(self, email: str = "root@example.com", password: str = "Complexpass#123"):
        self.goto()
        self.email_input.fill(email)
        self.password_input.fill(password)
        self.login_button.click()
        # Wait until redirected away from the login page
        self.page.wait_for_url("**/web/**", timeout=15000)
