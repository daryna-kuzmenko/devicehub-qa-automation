import pytest


@pytest.mark.api
@pytest.mark.smoke
def test_login_with_valid_admin_credentials(api_client):

    response = api_client.post(
        "/api/auth/login",
        json={
            "username": "admin",
            "password": "admin123"
        }
    )
    assert response.status_code == 200
    body = response.json()
    assert "access_token" in body
    assert body["access_token"]
    assert body["token_type"] == "bearer"
    assert body["role"] == "ADMIN"


@pytest.mark.api
def test_login_with_invalid_credentials(api_client):
    response = api_client.post(
        "/api/auth/login",
        json={
            "username": "admin",
            "password": "admin"
        }
    )

    assert response.status_code == 401
    body = response.json()
    assert body["code"] == "UNAUTHORIZED"
    assert body["message"] == "Invalid credentials"
    assert "access_token" not in body