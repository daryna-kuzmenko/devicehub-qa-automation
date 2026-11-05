from playwright.sync_api import Page, expect
from pages.playwright.login_page import LoginPage

def test_login_valid(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("admin", "admin123")
    expect(page.get_by_role("heading", name="Devices")).to_be_visible()
    expect(page.locator("#current-role")).to_have_text("Role: ADMIN")


def test_login_invalid(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("admin", "admin1234")
    expect(page.locator(".error")).to_have_text("Invalid credentials")