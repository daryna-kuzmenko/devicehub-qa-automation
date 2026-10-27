import pytest

from utils.device_helpers import (
    find_device_id_by_serial,
    wait_for_device_status,
)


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


@pytest.mark.db
def test_device_deletion_consistency(
    api_client,
    admin_headers,
    db_client,
    reset_test_data
):
    device_data = {
        "serial_number": "DEV-00027",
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

    response = api_client.delete(
        f"/api/devices/{device_id}",
        headers=admin_headers
    )
    assert response.status_code == 204, (
        f"Expected 204, got {response.status_code}. "
        f"Response: {response.text}"
    )
    query = "SELECT * FROM devices WHERE id = %s"
    device = db_client.fetch_one(query, (device_id,))
    assert device is None


@pytest.mark.db
def test_device_status_history_consistency(
    api_client,
    admin_headers,
    db_client,
    reset_test_data
):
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
    query = "SELECT * FROM status_history WHERE device_id = %s ORDER BY timestamp DESC LIMIT 1"
    history = db_client.fetch_one(query, (device_id,))
    assert history is not None
    assert history["device_id"] == device_id
    assert history["old_status"] == "OFFLINE"
    assert history["new_status"] == "ONLINE"
    assert history["reason"] == "heartbeat"