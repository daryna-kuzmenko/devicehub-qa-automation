from playwright.sync_api import Page


class EditDevicePage:
    def __init__(self, page: Page):
        self.page  = page

    def edit_device(self, name, firmware):
        self.page.locator('#device-name-input').fill(name)
        self.page.locator('#firmware-version').fill(firmware)
        self.page.locator('#save-device').click()

