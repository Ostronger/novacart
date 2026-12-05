import os
from pathlib import Path


def get_db_password():
    password_file = os.getenv("DB_PASSWORD_FILE")

    if password_file:
        return Path(password_file).read_text(
            encoding="utf-8"
        ).rstrip("\r\n")

    return os.getenv("DB_PASSWORD", "")


class Config:
    APP_HOST = "0.0.0.0"
    APP_PORT = int(os.getenv("APP_PORT", "8000"))

    DB_HOST = os.getenv("DB_HOST", "db")
    DB_PORT = int(os.getenv("DB_PORT", "5432"))
    DB_NAME = os.getenv("DB_NAME", "novacart")
    DB_USER = os.getenv("DB_USER", "novacart_user")
    DB_PASSWORD = get_db_password()

    REDIS_HOST = os.getenv("REDIS_HOST", "cache")
    REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))