from playwright.sync_api import Page


class DevicesPage:
    def __init__(self, page: Page):
        self.page = page

    def click_create_device(self):
        self.page.locator("#create-device").click()