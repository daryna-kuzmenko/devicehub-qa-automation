
import os

from dotenv import load_dotenv


load_dotenv()


class Config:
    BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")
    UI_BASE_URL = os.getenv("UI_BASE_URL", "http://localhost:8000")

    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", "5432"))
    DB_NAME = os.getenv("DB_NAME", "devicehub")
    DB_USER = os.getenv("DB_USER", "devicehub")
    DB_PASSWORD = os.getenv("DB_PASSWORD")
