
import time

import pytest

from utils.device_helpers import (
    find_device_id_by_serial,
    wait_for_device_status,
)


@pytest.mark.integration
def test_command_execution_persisted_in_db(
    api_client,
    admin_headers,
    db_client,
    reset_test_data,
):
    device_id = find_device_id_by_serial(
        api_client,
        admin_headers,
        "DEV-00001",
    )

    wait_for_device_status(
        api_client,
        admin_headers,
        device_id,
        "ONLINE",
    )

    response = api_client.post(
        f"/api/devices/{device_id}/commands",
        json={"type": "SYNC"},
        headers=admin_headers,
    )

    assert response.status_code == 202

    command = response.json()
    command_id = command["id"]

    assert command["status"] == "PENDING"

    # Wait for asynchronous command execution
    deadline = time.monotonic() + 30

    while time.monotonic() < deadline:
        response = api_client.get(
            f"/api/commands/{command_id}",
            headers=admin_headers,
        )

        assert response.status_code == 200

        command = response.json()

        if command["status"] == "SUCCESS":
            break

        if command["status"] == "FAILED":
            pytest.fail(
                f"Command {command_id} failed: "
                f"{command.get('error_message')}"
            )

        time.sleep(1)
    else:
        pytest.fail(
            f"Command {command_id} did not reach SUCCESS "
            f"within 30 seconds. Last status: {command['status']}"
        )

    query = "SELECT * FROM commands WHERE id = %s"

    db_command = db_client.fetch_one(
        query,
        (command_id,),
    )

    assert db_command is not None
    assert db_command["device_id"] == device_id
    assert db_command["type"] == "SYNC"
    assert db_command["status"] == "SUCCESS"
    assert db_command["correlation_id"] == command["correlation_id"]
