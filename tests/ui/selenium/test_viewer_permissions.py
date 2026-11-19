from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pages.selenium.login_page import LoginPage


def test_viewer_permissions(driver, reset_test_data):
    login_page = LoginPage(driver)
    login_page.open()
    login_page.login("viewer", "viewer123")

    heading = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.TAG_NAME, "h1"))
    )
    assert heading.text == "Devices"

    create_device = driver.find_elements(By.ID, "create-device")
    assert not create_device

    device_link = WebDriverWait(driver, 10).until(
    EC.element_to_be_clickable(
        (By.CSS_SELECTOR, "#devices-table .device-link"))
    )
    device_link.click()

    WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.ID, "commands"))
    )

    edit_device = driver.find_elements(By.ID, "edit-device")
    assert not edit_device

    delete_device = driver.find_elements(By.ID, "delete-device")
    assert not delete_device