from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class DeviceDetailsPage:
    def __init__(self, driver):
        self.driver = driver
    def get_serial_number(self):
        return WebDriverWait(self.driver, 10).until(
            EC.visibility_of_element_located((By.ID, "serial"))
        ).text

    def get_firmware(self):
        return WebDriverWait(self.driver, 10).until(
            EC.visibility_of_element_located((By.ID, "firmware"))
        ).text

    def get_status(self):
        return WebDriverWait(self.driver, 10).until(
            EC.visibility_of_element_located((By.ID, "status"))
        ).text


    def get_latest_command_status(self):
        status = WebDriverWait(self.driver, 10).until(
            EC.visibility_of_element_located((
                By.CSS_SELECTOR,
                "#commands tr:nth-child(2) td:nth-child(3)"
            ))
        )
        return status.text