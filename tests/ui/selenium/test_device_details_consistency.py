from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from pages.selenium.login_page import LoginPage
from config import Config
from pages.selenium.device_details_page import DeviceDetailsPage

def test_device_details_consistency(driver, api_client, admin_headers, reset_test_data):
    response = api_client.get(
        "/api/devices",
        headers=admin_headers
    )
    assert response.status_code == 200
    devices_data = response.json()
   
    device = devices_data["items"][0]
    login_page = LoginPage(driver)
    login_page.open()
    login_page.login("admin", "admin123")
    driver.get(f"{Config.UI_BASE_URL}/web/devices/{device['id']}")
    
    details_page = DeviceDetailsPage(driver)

    assert details_page.get_serial_number() == device["serial_number"]
    assert details_page.get_firmware() == device["firmware_version"]

    current_response = api_client.get(
        f"/api/devices/{device['id']}",
        headers=admin_headers
    )
    assert current_response.status_code == 200

    current_device = current_response.json()
    assert details_page.get_status() == current_device["status"]