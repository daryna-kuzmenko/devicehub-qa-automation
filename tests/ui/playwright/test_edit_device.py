from playwright.sync_api import Page, expect
from pages.playwright.login_page import LoginPage
from pages.playwright.device_details_page import DeviceDetailsPage
from pages.playwright.edit_device_page import EditDevicePage
from config import Config

def test_edit_device(page: Page, reset_test_data, api_client, admin_headers):
    device_data = {
        "serial_number": "DEV-54321",
        "name": "UI Test Device",
        "firmware_version": "1.0.0"
    }
    response = api_client.post(
        "/api/devices",
        json=device_data,
        headers=admin_headers
    )
    assert response.status_code == 201
    body = response.json()
    device_id = body["id"]

    login_page = LoginPage(page)
    login_page.open()
    login_page.login("admin", "admin123")

    page.goto(f"{Config.UI_BASE_URL}/web/devices/{device_id}")

    device_details_page = DeviceDetailsPage(page)
    device_details_page.click_edit_device()
    edit_device_page = EditDevicePage(page)
    edit_device_page.edit_device("Updated UI Device", "2.0.0")

    expect(page.locator("#device-name")).to_have_text("Updated UI Device")
    expect(page.locator("#serial")).to_have_text("DEV-54321")
    expect(page.locator("#firmware")).to_have_text("2.0.0")
    expect(page.locator("#status")).to_have_text("OFFLINE")