from playwright.sync_api import Page, expect
from pages.playwright.login_page import LoginPage
from pages.playwright.device_details_page import DeviceDetailsPage
from config import Config

def test_delete_device(page: Page, reset_test_data, api_client, admin_headers):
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
    device_details_page.click_delete_device()
    expect(page.get_by_role("heading", name="Devices")).to_be_visible()
    
    response = api_client.get(
        f"/api/devices/{device_id}",
        headers=admin_headers
    )
    assert response.status_code == 404