import pytest


@pytest.mark.db
def test_created_device_persisted_in_db(
    api_client,
    admin_headers,
    reset_test_data,
    db_client
):
    device_data = {
        "serial_number": "DEV-00025",
        "name": "Database Test Device",
        "firmware_version": "1.0.0"
    }
    response = api_client.post(
        "/api/devices",
        json=device_data,
        headers=admin_headers
    )
    assert response.status_code == 201, (
        f"Expected 201, got {response.status_code}. "
        f"Response: {response.text}"
    )
    body = response.json()
    device_id = body["id"]
    query = "SELECT * FROM devices WHERE id = %s"
    device = db_client.fetch_one(query, (device_id,))
    assert device is not None
    assert device["serial_number"] == device_data["serial_number"]
    assert device["firmware_version"] == device_data["firmware_version"]
    assert device["id"] == device_id
    assert device["name"] == device_data["name"]
    assert device["status"] == "OFFLINE"


@pytest.mark.db
def test_updated_device_persisted_in_db(
    api_client,
    admin_headers,
    reset_test_data,
    db_client
):
    device_data = {
        "serial_number": "DEV-00026",
        "name": "Original Device",
        "firmware_version": "1.0.0"
    }
    response = api_client.post(
        "/api/devices",
        json=device_data,
        headers=admin_headers
    )
    assert response.status_code == 201, (
        f"Expected 201, got {response.status_code}. "
        f"Response: {response.text}"
    )
    body = response.json()
    device_id = body["id"]
    update_data = {
        "name": "Updated Device",
        "firmware_version": "2.0.0"
    }
    response = api_client.patch(
        f"/api/devices/{device_id}",
        json=update_data,
        headers=admin_headers
    )
    assert response.status_code == 200, (
        f"Expected 200, got {response.status_code}. "
        f"Response: {response.text}"
    )
    query = "SELECT * FROM devices WHERE id = %s"
    device = db_client.fetch_one(query, (device_id,))
    assert device is not None
    assert device["serial_number"] == device_data["serial_number"]
    assert device["firmware_version"] == update_data["firmware_version"]
    assert device["name"] == update_data["name"]