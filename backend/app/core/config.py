import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(PROJECT_ROOT / ".env")


class Settings:
    APP_NAME: str = os.getenv("APP_NAME", "HazineAI")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    DB_SERVER: str = os.getenv("DB_SERVER", "DESKTOP-SU9KRL2")
    DB_NAME: str = os.getenv("DB_NAME", "HazineAI")
    DB_DRIVER: str = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")
    DB_TRUSTED_CONNECTION: str = os.getenv("DB_TRUSTED_CONNECTION", "yes")
    DB_ENCRYPT: str = os.getenv("DB_ENCRYPT", "yes")
    DB_TRUST_SERVER_CERTIFICATE: str = os.getenv("DB_TRUST_SERVER_CERTIFICATE", "yes")
    DB_CONNECTION_TIMEOUT: int = int(os.getenv("DB_CONNECTION_TIMEOUT", "30"))


settings = Settings()
