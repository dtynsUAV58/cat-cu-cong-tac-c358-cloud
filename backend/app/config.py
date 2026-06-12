import os
from functools import lru_cache


class Settings:
    REQUIRED_LOGIN_USERNAME = "DTYNS"
    REQUIRED_LOGIN_PASSWORD = "040820044@"
    REQUIRED_LOGIN_FULL_NAME = "DTYNS"
    SECRET_KEY = os.getenv("SECRET_KEY", "change-me-dev-only")
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./c358_cloud.db")
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
    CORS_ORIGINS = [
        x.strip()
        for x in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173,http://192.168.213.207:5173",
        ).split(",")
        if x.strip()
    ]
    ADMIN_DEFAULT_USERNAME = os.getenv("ADMIN_DEFAULT_USERNAME", "DTYNS")
    ADMIN_DEFAULT_PASSWORD = os.getenv("ADMIN_DEFAULT_PASSWORD", "040820044@")
    ADMIN_DEFAULT_FULL_NAME = os.getenv("ADMIN_DEFAULT_FULL_NAME", "DTYNS")


@lru_cache
def get_settings():
    return Settings()
