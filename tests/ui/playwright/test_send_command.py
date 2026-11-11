from playwright.sync_api import Page, expect
from pages.playwright.login_page import LoginPage
from pages.playwright.device_details_page import DeviceDetailsPage
from config import Config

from utils.device_helpers import (
    find_device_id_by_serial,
    wait_for_device_status,
)


def test_send_command(page: Page, reset_test_data, api_client, admin_headers):
    
    
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("admin", "admin123")

    device_id = find_device_id_by_serial(
        api_client,
        admin_headers,
        "DEV-00001"
    )
    wait_for_device_status(
        api_client, 
        admin_headers, 
        device_id, 
        "ONLINE"
    )
    page.goto(f"{Config.UI_BASE_URL}/web/devices/{device_id}")
    
    device_details_page = DeviceDetailsPage(page)
    commands_before = page.locator("#commands tbody tr").count()
    device_details_page.send_command("SYNC")
    expect(page.locator("#commands tbody tr")).to_have_count(commands_before + 1)
    expect(
        page.get_by_role("table").filter(
            has=page.get_by_role("cell", name="SYNC", exact=True)
        ).get_by_role("cell", name="SYNC", exact=True).first
    ).to_have_text("SYNC")
    