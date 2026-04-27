from playwright.sync_api import Page


class BasePage:
    def __init__(self, page: Page):
        self.page = page

    def navigate(self, path: str = ""):
        self.page.goto(f"http://localhost:5080{path}")

    def wait_for_url_contains(self, fragment: str, timeout: int = 10000):
        self.page.wait_for_url(f"**{fragment}**", timeout=timeout)