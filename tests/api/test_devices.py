import pytest
import time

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


@pytest.mark.api
@pytest.mark.parametrize(
    "name_length",
    [3, 50]
)
def test_create_device_with_valid_name_boundary(
    api_client,
    admin_token,
    name_length,
    reset_test_data
):
    name = "A" * name_length
    device_data = {
        "serial_number": "DEV-00060",
        "name": name,
        "firmware_version": "1.2.3"
    }
    
    headers = {
        "Authorization": f"Bearer {admin_token}"
    }
    response = api_client.post(
        "/api/devices",
        json=device_data,
        headers=headers
    )   
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == name

@pytest.mark.api
@pytest.mark.parametrize(
    "name_length, expected_message",
    [
    (2, "name: String should have at least 3 characters"),
    (51, "name: String should have at most 50 characters")
]
)
def test_reject_device_with_invalid_name_boundary(
    api_client,
    admin_token,
    name_length,
    expected_message,
    reset_test_data
):
    name = "A" * name_length
    device_data = {
        "serial_number": "DEV-00060",
        "name": name,
        "firmware_version": "1.2.3"
    }
    
    headers = {
        "Authorization": f"Bearer {admin_token}"
    }
    response = api_client.post(
        "/api/devices",
        json=device_data,
        headers=headers
    )   
    assert response.status_code == 400
    body = response.json()
    assert body["code"] == "VALIDATION_ERROR"
    assert body["message"] == expected_message


@pytest.mark.api
@pytest.mark.parametrize(
    "serial_number",
    [
        "12345",
        "DEV12345",
        "DEV-1234",
        "DEV-123456",
        "DEV-ABCDE"
    ]
)
def test_reject_device_with_invalid_serial_number(
    api_client, 
    admin_token, 
    serial_number,
    reset_test_data
):
    device_data = {
        "serial_number": serial_number,
        "name": "Warehouse Sensor 2",
        "firmware_version": "1.2.3"
    }
    headers = {
        "Authorization": f"Bearer {admin_token}"
    }
    response = api_client.post(
        "/api/devices",
        json=device_data,
        headers=headers
    )
    assert response.status_code == 400
    body = response.json()
    assert body["code"] == "VALIDATION_ERROR"
    assert body["message"] == "serial_number: Value error, serial_number must match DEV-XXXXX"


@pytest.mark.api
@pytest.mark.parametrize(
    "firmware_version",
    [
        "1.2",
        "1.1.1.1",
        "1.a.3",
        ""
    ]
) 
def test_reject_device_with_invalid_firmware_version(
    api_client, 
    admin_token, 
    firmware_version, 
    reset_test_data
):
    device_data = {
        "serial_number": "DEV-00050",
        "name": "Warehouse Sensor 2",
        "firmware_version": firmware_version
    }
    headers = {
        "Authorization": f"Bearer {admin_token}"
    }
    response = api_client.post(
        "/api/devices",
        json=device_data,
        headers=headers
    )
    assert response.status_code == 400
    body = response.json()
    assert body["code"] == "VALIDATION_ERROR"
    assert body["message"] == "firmware_version: Value error, firmware_version must match X.Y.Z"


@pytest.mark.api
def test_reject_device_with_duplicate_serial_number(
    api_client, 
    admin_token,  
    reset_test_data
):
    device_data = {
        "serial_number": "DEV-00050",
        "name": "Warehouse Sensor 2",
        "firmware_version": "1.2.3"
    }
    headers = {
        "Authorization": f"Bearer {admin_token}"
    }   
    create_response = api_client.post(
        "/api/devices",
        json=device_data,
        headers=headers
    ) 
    assert create_response.status_code == 201
    duplicate_device_data = {
        "serial_number": "DEV-00050",
        "name": "Warehouse Sensor 3",
        "firmware_version": "1.2.3"
    }
    duplicate_response = api_client.post(
        "/api/devices",
        json=duplicate_device_data,
        headers=headers
    ) 
    assert duplicate_response.status_code == 409
    body = duplicate_response.json()
    assert body["code"] == "DUPLICATE_SERIAL"
    assert body["message"] == "Serial number already exists"


@pytest.mark.api
def test_viewer_cannot_create_device(
    api_client, 
    viewer_token,  
    reset_test_data
):
    device_data = {
        "serial_number": "DEV-00050",
        "name": "Warehouse Sensor 2",
        "firmware_version": "1.2.3"
    }
    headers = {
        "Authorization": f"Bearer {viewer_token}"
    }   
    response = api_client.post(
        "/api/devices",
        json=device_data,
        headers=headers
    )
    assert response.status_code == 403
    data = response.json()
    assert data["code"] == "FORBIDDEN"
    assert data["message"] == "ADMIN role is required"


@pytest.mark.api
def test_viewer_cannot_update_device(
    api_client, 
    admin_token,
    viewer_token,  
    reset_test_data
):
    device_data = {
        "serial_number": "DEV-00060",
        "name": "Warehouse Sensor 5",
        "firmware_version": "1.2.3"
    }
    headers = {
        "Authorization": f"Bearer {admin_token}"
    }   
    response = api_client.post(
        "/api/devices",
        json=device_data,
        headers=headers
    )
    assert response.status_code == 201
    body = response.json()
    device_id = body["id"]
    device_data_for_viewer = {
        "name": "Updated Sensor"
    }
    headers_for_viewer = {
        "Authorization": f"Bearer {viewer_token}"
    }   
    response_for_viewer = api_client.patch(
        f"/api/devices/{device_id}",
        json=device_data_for_viewer,
        headers=headers_for_viewer
    )
    assert response_for_viewer.status_code == 403
    body_for_viewer = response_for_viewer.json()
    assert body_for_viewer["code"] == "FORBIDDEN"
    assert body_for_viewer["message"] == "ADMIN role is required"


@pytest.mark.api
def test_viewer_cannot_delete_device(
    api_client, 
    admin_token,
    viewer_token,  
    reset_test_data
):
    device_data = {
        "serial_number": "DEV-00070",
        "name": "Warehouse Sensor 6",
        "firmware_version": "1.2.3"
    }
    headers = {
        "Authorization": f"Bearer {admin_token}"
    }   
    response = api_client.post(
        "/api/devices",
        json=device_data,
        headers=headers
    )
    assert response.status_code == 201
    body = response.json()
    device_id = body["id"]

    headers_for_viewer = {
        "Authorization": f"Bearer {viewer_token}"
    }   
    response_for_viewer = api_client.delete(
        f"/api/devices/{device_id}",
        headers=headers_for_viewer
    )
    assert response_for_viewer.status_code == 403
    body_for_viewer = response_for_viewer.json()
    assert body_for_viewer["code"] == "FORBIDDEN"
    assert body_for_viewer["message"] == "ADMIN role is required"


@pytest.mark.api
def test_viewer_cannot_send_command(
    api_client, 
    admin_token,
    viewer_token,  
    reset_test_data
):
    headers = {
        "Authorization": f"Bearer {admin_token}"
    }   
    response = api_client.get(
        "/api/devices",
        headers=headers
    )
    assert response.status_code == 200
    body = response.json()
    device_id = None
    for device in body["items"]:
        if device["serial_number"] == "DEV-00001":
            device_id = device["id"]
            break
    assert device_id is not None, "DEV-00001 was not found"
    device_data_for_viewer = {
        "type": "SYNC"
    }
    headers_for_viewer = {
        "Authorization": f"Bearer {viewer_token}"
    }   
    response_for_viewer = api_client.post(
        f"/api/devices/{device_id}/commands",
        json=device_data_for_viewer,
        headers=headers_for_viewer
    )
    assert response_for_viewer.status_code == 403
    body_for_viewer = response_for_viewer.json()
    assert body_for_viewer["code"] == "FORBIDDEN"
    assert body_for_viewer["message"] == "ADMIN role is required"


@pytest.mark.api
def test_filter_devices_by_status_and_name(
    api_client,
    admin_token,
    reset_test_data
):
    params = {
        "status": "OFFLINE",
        "name": "Office"
    }
    headers = {
        "Authorization": f"Bearer {admin_token}"
    }   
    response = api_client.get(
        "/api/devices",
        params=params,
        headers=headers
    )
    assert response.status_code == 200
    body = response.json()
    assert body["items"]
    for item in body["items"]:
        assert item["status"] == "OFFLINE"
        assert "Office" in item["name"]


@pytest.mark.parametrize(
    "parameter_name, parameter_value",
    [
        ("status", "INVALID"),
        ("name", "Nonexistent")
    ]
)
@pytest.mark.api
def test_filter_devices_with_no_matches(
    api_client,
    admin_token,
    parameter_name,
    parameter_value,
    reset_test_data
):
    params = {
        parameter_name: parameter_value
    }
    headers = {
        "Authorization": f"Bearer {admin_token}"
    }   
    response = api_client.get(
        "/api/devices",
        params=params,
        headers=headers
    )
    assert response.status_code == 200
    body = response.json()
    assert body["items"] == []
    assert body["total"] == 0


@pytest.mark.api
def test_devices_pagination(
    api_client,
    admin_token,
    reset_test_data
):
    params = {
        "page": 1,
        "size": 2
    }
    headers = {
        "Authorization": f"Bearer {admin_token}"
    }   
    response = api_client.get(
        "/api/devices",
        params=params,
        headers=headers
    )
    assert response.status_code == 200
    body = response.json()
    assert body["page"] == 1
    assert body["size"] == 2
    assert len(body["items"]) == 2


@pytest.mark.api
def test_devices_pagination_out_of_range(
    api_client,
    admin_token,
    reset_test_data
):
    params = {
        "page": 3,
        "size": 2
    }
    headers = {
        "Authorization": f"Bearer {admin_token}"
    }   
    response = api_client.get(
        "/api/devices",
        params=params,
        headers=headers
    )
    assert response.status_code == 200
    body = response.json()
    assert body["page"] == 3
    assert body["size"] == 2
    assert body["items"] == []


@pytest.mark.parametrize(
    "page, size",
    [
        (0, 2),
        (1, 0)
    ]
)
@pytest.mark.api
def test_reject_invalid_pagination(
    api_client,
    admin_token,
    page,
    size,
    reset_test_data
):
    params = {
        "page": page,
        "size": size
    }
    headers = {
        "Authorization": f"Bearer {admin_token}"
    }   
    response = api_client.get(
        "/api/devices",
        params=params,
        headers=headers
    )
    assert response.status_code == 400
    body = response.json()
    assert body["code"] == "VALIDATION_ERROR"
    assert body["message"] == "Invalid pagination"


@pytest.mark.api
def test_update_offline_device(
    api_client,
    admin_token,
    reset_test_data
):
    headers = {
        "Authorization": f"Bearer {admin_token}"
    }   
    response = api_client.get(
        "/api/devices",
        headers=headers
    )
    assert response.status_code == 200
    body = response.json()
    device_id = None

    for device in body["items"]:
        if device["serial_number"] == "DEV-00002":
            device_id = device["id"]
            break

    assert device_id is not None, "DEV-00002 was not found"

    update_data = {
        "name": "Office Sensor Updated",
        "firmware_version": "1.2.0"
    } 
    response = api_client.patch(
        f"/api/devices/{device_id}",
        json=update_data,
        headers=headers
    )
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Office Sensor Updated"
    assert body["firmware_version"] == "1.2.0"
    response = api_client.get(
        f"/api/devices/{device_id}",
        headers=headers
    )   
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "OFFLINE"
    assert body["name"] == "Office Sensor Updated"
    assert body["firmware_version"] == "1.2.0"


@pytest.mark.api
def test_reject_update_online_device(
    api_client,
    admin_token,
    reset_test_data
):
    headers = {
        "Authorization": f"Bearer {admin_token}"
    }   
    response = api_client.get(
        "/api/devices",
        headers=headers
    )
    assert response.status_code == 200
    body = response.json()
    device_id = None
    for device in body["items"]:
        if device["serial_number"] == "DEV-00001":
            device_id = device["id"]
            break
    assert device_id is not None, "DEV-00001 was not found"
    deadline = time.time() + 10
    while time.time() < deadline:
        response = api_client.get(
            f"/api/devices/{device_id}",
            headers=headers
        )
        body = response.json()
        if body["status"] == "ONLINE":
            break
        time.sleep(0.5)

    assert body["status"] == "ONLINE", "DEV-00001 did not become ONLINE within 10 seconds"

    update_data = {
        "name": "Warehouse Sensor Updated",
        "firmware_version": "1.3.0"
    }
    response = api_client.patch(
        f"/api/devices/{device_id}",
        json=update_data,
        headers=headers
    )
    assert response.status_code == 409
    body = response.json()
    assert body["code"] == "DEVICE_ONLINE"
    assert body["message"] == "Online device cannot be updated"
    response = api_client.get(
        f"/api/devices/{device_id}",
        headers=headers
    )   
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ONLINE"
    assert body["name"] == "Warehouse Sensor"
    assert body["firmware_version"] == "1.2.0"


@pytest.mark.api
def test_delete_offline_device(
    api_client,
    admin_token,
    reset_test_data
):
    device_data = {
        "serial_number": "DEV-00050",
        "name": "Second Device 1",
        "firmware_version": "1.2.3"
    }
    headers = {
            "Authorization": f"Bearer {admin_token}"
        }   
    response = api_client.post(
        "/api/devices",
        json=device_data,
        headers=headers
    )
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "OFFLINE"
    device_id = body["id"]

    response = api_client.delete(
        f"/api/devices/{device_id}",
        headers=headers
    )
    assert response.status_code == 204

    response = api_client.get(
        f"/api/devices/{device_id}",
        headers=headers
    )
    assert response.status_code == 404
    body = response.json()
    assert body["code"] == "DEVICE_NOT_FOUND"
    assert body["message"] == "Device was not found"


@pytest.mark.api
def test_reject_delete_online_device(
    api_client,
    admin_token,
    reset_test_data
):
    headers = {
        "Authorization": f"Bearer {admin_token}"
    }   
    response = api_client.get(
        "/api/devices",
        headers=headers
    )
    assert response.status_code == 200
    body = response.json()
    device_id = None
    for item in body["items"]:
        if item["serial_number"] == "DEV-00001":
            device_id = item["id"]
            break
    assert device_id is not None, "DEV-00001 was not found"
    deadline = time.time() + 10
    while time.time() < deadline:
        response = api_client.get(
            f"/api/devices/{device_id}",
            headers=headers
        )
        body = response.json()
        if body["status"] == "ONLINE":
            break 
        time.sleep(0.5)
    assert body["status"] == "ONLINE", "DEV-00001 did not become ONLINE within 10 seconds"
    response = api_client.delete(
        f"/api/devices/{device_id}",
        headers=headers
    )
    assert response.status_code == 409
    body = response.json()
    assert body["code"] == "DEVICE_ONLINE"
    assert body["message"] == "Online device cannot be deleted"

    response = api_client.get(
        f"/api/devices/{device_id}",
        headers=headers
    )
    assert response.status_code == 200
    body = response.json()
    assert body["serial_number"] == "DEV-00001"


@pytest.mark.api
def test_create_command_for_online_device(
    api_client,
    admin_token,
    reset_test_data
):
    headers = {
        "Authorization": f"Bearer {admin_token}"
    }   
    response = api_client.get(
        "/api/devices",
        headers=headers
    )
    assert response.status_code == 200
    body = response.json()
    device_id = None
    for item in body["items"]:
        if item["serial_number"] == "DEV-00001":
            device_id = item["id"]
            break
    assert device_id is not None, "DEV-00001 was not found"
    deadline = time.time() + 10
    while time.time() < deadline:
        response = api_client.get(
            f"/api/devices/{device_id}",
            headers=headers
        )
        body = response.json()
        if body["status"] == "ONLINE":
            break 
        time.sleep(0.5)
    assert body["status"] == "ONLINE", "DEV-00001 did not become ONLINE within 10 seconds"
    
    device_data = {
        "type": "SYNC"
    }
    response = api_client.post(
        f"/api/devices/{device_id}/commands",
        json=device_data,
        headers=headers
    )
    assert response.status_code == 202
    body = response.json()
    assert body["device_id"] == device_id
    assert body["type"] == "SYNC"
    assert body["status"] == "PENDING"
    assert body["id"]
    assert body["correlation_id"]


@pytest.mark.api
def test_reject_command_for_offline_device(
    api_client,
    admin_token,
    reset_test_data
):
    headers = {
        "Authorization": f"Bearer {admin_token}"
    }   
    response = api_client.get(
        "/api/devices",
        headers=headers
    )
    assert response.status_code == 200
    body = response.json()
    device_id = None
    for item in body["items"]:
        if item["serial_number"] == "DEV-00002":
            device_id = item["id"]
            break
    assert device_id is not None, "DEV-00002 was not found"
    deadline = time.time() + 10
    while time.time() < deadline:
        response = api_client.get(
            f"/api/devices/{device_id}",
            headers=headers
        )
        body = response.json()
        if body["status"] == "OFFLINE":
            break 
        time.sleep(0.5)
    assert body["status"] == "OFFLINE", "DEV-00002 did not become OFFLINE within 10 seconds"
    device_data = {
        "type": "SYNC"
    }
    response = api_client.post(
        f"/api/devices/{device_id}/commands",
        json=device_data,
        headers=headers
    )
    assert response.status_code == 409
    body = response.json()
    assert body["code"] == "DEVICE_OFFLINE"
    assert body["message"] == "Command cannot be sent to a device that is not ONLINE"