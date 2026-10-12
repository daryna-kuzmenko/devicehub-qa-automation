import pytest

@pytest.mark.api
@pytest.mark.smoke
def test_create_valid_device(api_client, admin_token, reset_test_data):
    headers = {
        "Authorization": f"Bearer {admin_token}"
    }
    device_data = {
        "serial_number": "DEV-00005",
        "name": "Warehouse Sensor 2",
        "firmware_version": "2.0.0"
    }
    response = api_client.post(
        "/api/devices",
        json=device_data,
        headers=headers
    )
    assert response.status_code == 201
    body = response.json()
    assert body["serial_number"] == device_data["serial_number"]
    assert body["name"] == device_data["name"]
    assert body["firmware_version"] == device_data["firmware_version"]
    assert body["status"] == "OFFLINE"
    device_id = body["id"]
    get_response = api_client.get(
        f"/api/devices/{device_id}",
        headers=headers
    )
    assert get_response.status_code == 200
    get_body = get_response.json()
    assert get_body["serial_number"] == device_data["serial_number"]
    assert get_body["name"] == device_data["name"]
    assert get_body["firmware_version"] == device_data["firmware_version"]
    assert get_body["status"] == "OFFLINE"
    assert get_body["id"] == device_id

