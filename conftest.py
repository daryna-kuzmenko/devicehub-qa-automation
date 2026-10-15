import pytest

from clients.api_client import ApiClient
from config import Config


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
