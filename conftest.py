import pytest

from clients.api_client import ApiClient
from config import Config


@pytest.fixture(scope="session")
def base_url():
    return Config.BASE_URL


@pytest.fixture(scope="session")
def api_client(base_url):
    return ApiClient(base_url)