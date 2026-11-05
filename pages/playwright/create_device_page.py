from playwright.sync_api import Page

class CreateDevicePage:
    def __init__(self, page: Page):
        self.page = page

    def create_device(self, serial, name, firmware):
        self.page.locator("#serial-number").fill(serial)
        self.page.locator("#device-name-input").fill(name)
        self.page.locator("#firmware-version").fill(firmware)
        self.page.locator("#save-device").click()