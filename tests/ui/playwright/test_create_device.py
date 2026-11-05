from playwright.sync_api import Page, expect
from pages.playwright.login_page import LoginPage
from pages.playwright.create_device_page import CreateDevicePage
from pages.playwright.devices_page import DevicesPage


def test_create_device(page: Page, reset_test_data):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("admin", "admin123")

    devices_page = DevicesPage(page)
    devices_page.click_create_device()

    create_device_page = CreateDevicePage(page)
    create_device_page.create_device("DEV-54321", "UI Test Device", "1.0.0")
    expect(page.locator("#device-name")).to_have_text("UI Test Device")
    expect(page.locator("#serial")).to_have_text("DEV-54321")
    expect(page.locator("#status")).to_have_text("OFFLINE")
    expect(page.locator("#firmware")).to_have_text("1.0.0")