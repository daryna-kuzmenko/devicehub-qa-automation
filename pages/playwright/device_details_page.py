from playwright.sync_api import Page

class DeviceDetailsPage:
    def __init__(self, page: Page):
        self.page = page

    def click_edit_device(self):
        self.page.locator("#edit-device").click()

    def click_delete_device(self):
        self.page.locator("#delete-device").click()

    def send_command(self, command):
        self.page.locator("#command-type").select_option(label=command)
        self.page.locator("#send-command").click()