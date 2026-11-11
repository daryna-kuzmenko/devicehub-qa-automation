from playwright.sync_api import Page, expect
from pages.playwright.login_page import LoginPage
from pages.playwright.devices_page import DevicesPage

def test_search(page: Page, reset_test_data, api_client, admin_headers):
    device_data = [
    {
        "serial_number": "DEV-54321",
        "name": "Office Sensor",
        "firmware_version": "1.0.0"
    },
    {
        "serial_number": "DEV-54322",
        "name": "Warehouse Sensor",
        "firmware_version": "1.0.0"
    }
]
    for device in device_data:
        response = api_client.post(
            "/api/devices",
            json=device,
            headers=admin_headers
        )
        assert response.status_code == 201

    login_page = LoginPage(page)
    login_page.open()
    login_page.login("admin", "admin123")

    devices_page = DevicesPage(page)
    devices_page.search_device("DEV-54321")
    expect(page.locator(".device-link", has_text="DEV-54321")).to_be_visible()
    expect(page.locator(".device-link", has_text="DEV-54322")).not_to_be_visible()

    devices_page.search_device("")
    devices_page.filter_by_status("ONLINE")
    expect(page.locator(".device-link", has_text="DEV-54321")).not_to_be_visible()
    expect(page.locator(".device-link", has_text="DEV-54322")).not_to_be_visible()

    devices_page.filter_by_status("OFFLINE")
    expect(page.locator(".device-link", has_text="DEV-54321")).to_be_visible()
    expect(page.locator(".device-link", has_text="DEV-54322")).to_be_visible()
