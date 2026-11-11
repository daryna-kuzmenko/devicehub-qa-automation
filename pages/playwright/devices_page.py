from playwright.sync_api import Page


class DevicesPage:
    def __init__(self, page: Page):
        self.page = page

    def click_create_device(self):
        self.page.locator("#create-device").click()

    def search_device(self, query):
        self.page.locator("#device-search").fill(query)

    def filter_by_status(self, status):   
        self.page.locator("#status-filter").select_option(label=status)
