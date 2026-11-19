import pytest

from clients.api_client import ApiClient
from config import Config

from clients.db_client import DbClient
from selenium import webdriver

from pathlib import Path

@pytest.fixture(scope="session")
def base_url():
    return Config.BASE_URL


@pytest.fixture(scope="session")
def api_client(base_url):
    return ApiClient(base_url)


@pytest.fixture(scope="session")
def admin_token(api_client):
    response = api_client.post(
        "/api/auth/login",
        json={
            "username": "admin",
            "password": "admin123"
        }
    )
    assert response.status_code == 200, (
        f"Admin login failed: {response.status_code} - {response.text}"
    )
    body = response.json()
    return body["access_token"]


@pytest.fixture
def reset_test_data(api_client):
    response = api_client.post("/test/reset")
    assert response.status_code == 200

    yield

    response = api_client.post("/test/reset")
    assert response.status_code == 200

@pytest.fixture(scope="session")
def viewer_token(api_client):
    response = api_client.post(
        "/api/auth/login",
            json={
                "username": "viewer",
                "password": "viewer123"
            }
        )
    assert response.status_code == 200, (
        f"Viewer login failed: {response.status_code} - {response.text}"
        )
    body = response.json()
    return body["access_token"] 


@pytest.fixture(scope="session")
def admin_headers(admin_token):
    return {
        "Authorization": f"Bearer {admin_token}"
    }


@pytest.fixture(scope="session")
def viewer_headers(viewer_token):
    return {
        "Authorization": f"Bearer {viewer_token}"
    }


@pytest.fixture(scope="session")
def db_client():
    client = DbClient()

    yield client

    client.close()


@pytest.fixture
def driver(request):
    options = webdriver.ChromeOptions()

    options.add_experimental_option(
        "prefs",
        {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
        }
    )

    driver = webdriver.Chrome(options=options)
    yield driver

    if request.node.rep_call.failed:
        Path("screenshots").mkdir(exist_ok=True)
        driver.save_screenshot(
            f"screenshots/{request.node.name}.png"
        )

    driver.quit()



def pytest_collection_modifyitems(items):
    for item in items:
        if item.path.parts and "ui" in item.path.parts:
            item.add_marker(pytest.mark.ui)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)