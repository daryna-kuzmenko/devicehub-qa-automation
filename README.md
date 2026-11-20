# DeviceHub Test Automation

Automated tests for DeviceHub, a simulated IoT device management system.

The suite covers REST API operations, web UI workflows, PostgreSQL persistence, and asynchronous device command execution. Tests run against a local Docker Compose environment containing the application backend, database, and TCP-connected device simulator.

## Tech Stack

| Component | Technology |
|---|---|
| Language | Python 3.12 |
| Test framework | Pytest |
| API testing | Requests |
| UI testing | Playwright, Selenium WebDriver |
| Database | PostgreSQL, psycopg |
| Test environment | Docker Compose |
| Reporting | JUnit XML, failure screenshots |

## Test Coverage

The suite contains 50 automated test cases.

| Layer | Tests | Coverage |
|---|---:|---|
| API | 35 | Authentication, authorization, device CRUD, validation, filtering, pagination, commands |
| Database | 4 | Device creation, update, deletion, status history |
| UI — Playwright | 7 | Login, device management, search, command execution |
| UI — Selenium | 3 | Device details, viewer permissions, command status transitions |
| Integration | 1 | Asynchronous command execution and database persistence |
| **Total** | **50** | |

API tests cover positive and negative scenarios, including input validation, access restrictions, and device operations.

Database tests check consistency between API operations and PostgreSQL records. UI tests exercise application workflows through Playwright and Selenium Page Objects.

### Integration Test: Command Execution

The integration test verifies a SYNC command across the REST API, device simulator, and PostgreSQL database.

```text
POST /api/devices/{id}/commands
             |
             v
     202 Accepted
     status: PENDING
             |
             v
      Device Simulator
             |
             v
  GET /api/commands/{id}
     status: SUCCESS
             |
             v
         PostgreSQL
     Verify command record
```

The test waits for the device to become online, submits the command, and polls the API until execution succeeds or a 30-second timeout is reached.

Once the command reaches `SUCCESS`, the test queries PostgreSQL and verifies the persisted command status, device ID, type, and correlation ID. A failed command or timeout causes the test to fail.

## Project Structure

```text
devicehub-qa-automation/
├── clients/
│   ├── api_client.py
│   └── db_client.py
├── pages/
│   ├── playwright/
│   └── selenium/
├── tests/
│   ├── api/
│   ├── db/
│   ├── integration/
│   └── ui/
│       ├── playwright/
│       └── selenium/
├── utils/
│   └── device_helpers.py
├── config.py
├── conftest.py
├── pytest.ini
├── requirements.txt
└── .env.example
```

### Framework Components

| Component | Responsibility |
|---|---|
| `clients/` | Reusable REST API and PostgreSQL clients |
| `pages/` | Page Object Model implementations for UI interactions |
| `tests/` | Test cases organized by testing layer |
| `utils/device_helpers.py` | Device lookup and status polling |
| `conftest.py` | Shared fixtures, browser setup, and Pytest hooks |
| `config.py` | Environment-based configuration |
| `pytest.ini` | Test discovery, markers, and Playwright options |

### Test Data and Synchronization

Pytest fixtures manage API authentication, database connections, and browser setup.

Tests requiring a controlled application state use the `reset_test_data` fixture. Device status checks use polling to handle asynchronous simulator activity.

The integration test uses a bounded polling loop rather than a fixed delay to wait for command completion.

## Environment Setup

### Prerequisites

- Python 3.12
- Running DeviceHub test environment
- PostgreSQL accessible from the test host
- Google Chrome for Selenium tests

The DeviceHub environment is managed separately through Docker Compose.

| Service | Purpose | Host port |
|---|---|---|
| Backend | REST API, Web UI, TCP server | 8000, 9000 |
| PostgreSQL | Application database | 5432 |
| Device Simulator | Simulated device communication | — |

The simulator connects to the backend over TCP and is required for tests involving device status and command execution.

### Install Dependencies

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install Python dependencies and the Playwright Chromium browser:

```powershell
pip install -r requirements.txt
python -m playwright install chromium
```

### Configuration

Copy `.env.example` to `.env` and configure the local environment:

```dotenv
BASE_URL=http://localhost:8000
UI_BASE_URL=http://localhost:8000

DB_HOST=localhost
DB_PORT=5432
DB_NAME=devicehub
DB_USER=devicehub
DB_PASSWORD=your_password
```

Configuration is loaded through `python-dotenv`. The `.env` file is excluded from version control.

The backend, database, and device simulator must be running before executing the test suite.

## Running Tests

Run the complete suite:

```powershell
pytest -q
```

Run tests by layer:

```powershell
pytest -m api
pytest -m db
pytest -m ui
pytest -m integration
```

Run the smoke subset:

```powershell
pytest -m smoke
```

Markers are registered in `pytest.ini`. UI tests are marked automatically during collection. The smoke subset contains two API tests.

Last verified full-suite execution:

```text
50 passed
```

## Reporting

Generate a JUnit XML report:

```powershell
pytest -q --junitxml=reports/junit.xml
```

Screenshots are captured automatically when UI tests fail:

| Framework | Screenshot location |
|---|---|
| Playwright | `reports/playwright/` |
| Selenium | `screenshots/` |

Playwright screenshot capture is configured through `pytest.ini`. Selenium screenshots are captured by the browser fixture after a failed test.

Generated reports and screenshots are excluded from version control.

## Limitations

The DeviceHub application source and Docker Compose configuration are maintained outside this repository.

Running the complete test suite requires a compatible DeviceHub environment with the expected API endpoints, database schema, test accounts, and device simulator.

This repository contains the automation framework only.