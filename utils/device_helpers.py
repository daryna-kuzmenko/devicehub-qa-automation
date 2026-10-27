import time

def find_device_id_by_serial(api_client, headers, serial_number):
    response = api_client.get(
        "/api/devices",
        headers=headers
    )
    assert response.status_code == 200

    body = response.json()

    for device in body["items"]:
        if device["serial_number"] == serial_number:
            return device["id"]

    assert False, f"Device {serial_number} was not found"


def wait_for_device_status(
    api_client,
    headers,
    device_id,
    expected_status,
    timeout=10
):
    deadline = time.time() + timeout

    while time.time() < deadline:
        response = api_client.get(
            f"/api/devices/{device_id}",
            headers=headers
        )
        assert response.status_code == 200

        body = response.json()

        if body["status"] == expected_status:
            return

        time.sleep(0.5)

    assert False, (
        f"Device {device_id} did not reach status "
        f"{expected_status} within {timeout} seconds"
    )