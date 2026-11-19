
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

from config import Config
from pages.selenium.login_page import LoginPage
from pages.selenium.device_details_page import DeviceDetailsPage
from utils.device_helpers import find_device_id_by_serial, wait_for_device_status


def test_command_status_transition(
    driver, api_client, admin_headers, reset_test_data
):
    # Get the seeded device ID
    device_id = find_device_id_by_serial(
        api_client, admin_headers, "DEV-00001"
    )

    # Wait for the simulator to bring the device ONLINE
    wait_for_device_status(
        api_client, admin_headers, device_id, "ONLINE"
    )

    # Login as ADMIN
    login_page = LoginPage(driver)
    login_page.open()
    login_page.login("admin", "admin123")

    # Open device details
    driver.get(f"{Config.UI_BASE_URL}/web/devices/{device_id}")
    details_page = DeviceDetailsPage(driver)

    # Record the current command count
    WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.ID, "commands"))
    )
    previous_count = len(
        driver.find_elements(By.CSS_SELECTOR, "#commands tr")
    )

    # Send SYNC command
    command_select = Select(
        driver.find_element(By.ID, "command-type")
    )
    command_select.select_by_visible_text("SYNC")
    
    driver.find_element(By.ID, "send-command").click()

    # Wait for a new command to appear
    WebDriverWait(driver, 10).until(
        lambda d: len(
            d.find_elements(By.CSS_SELECTOR, "#commands tr")
        ) > previous_count
    )

    # Verify the newly created command type
    command_type = driver.find_element(
        By.CSS_SELECTOR,
        "#commands tr:nth-child(2) td:nth-child(2)"
    ).text
    assert command_type == "SYNC"

    # Identify the newly created command
    command_id = driver.find_element(
        By.CSS_SELECTOR,
        "#commands tr:nth-child(2) td:nth-child(1)"
    ).text

    # Poll until this specific command succeeds
    def command_completed(d):
        d.refresh()

        rows = d.find_elements(By.CSS_SELECTOR, "#commands tr")

        for row in rows[1:]:
            cells = row.find_elements(By.TAG_NAME, "td")

            if cells and cells[0].text == command_id:
                return cells[2].text == "SUCCESS"

        return False

    WebDriverWait(driver, 30, poll_frequency=2).until(
        command_completed,
        message=f"Command {command_id} did not reach SUCCESS"
    )

    assert details_page.get_latest_command_status() == "SUCCESS"