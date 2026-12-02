
import os
import logging
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# --------------------------------------------------
# Logging Configuration
# --------------------------------------------------

logger = logging.getLogger(__name__)

# --------------------------------------------------
# Environment Configuration
# --------------------------------------------------
BASE_DIR = Path(__file__).resolve().parents[1]
ENV_PATH = BASE_DIR / ".env"

if not ENV_PATH.exists():
    raise FileNotFoundError(
        f".env dosyası bulunamadı: {ENV_PATH}"
    )

load_dotenv(ENV_PATH)

DB_SERVER = os.getenv("DB_SERVER")
DB_NAME = os.getenv("DB_NAME")
DB_DRIVER = os.getenv("DB_DRIVER")
DB_TRUSTED_CONNECTION = os.getenv("DB_TRUSTED_CONNECTION", "yes")
DB_ENCRYPT = os.getenv("DB_ENCRYPT", "yes")
DB_TRUST_CERTIFICATE = os.getenv(
    "DB_TRUST_SERVER_CERTIFICATE", "yes"
)
DB_CONNECTION_TIMEOUT = int(
    os.getenv("DB_CONNECTION_TIMEOUT", "30")
)

# --------------------------------------------------
# Configuration Validation
# --------------------------------------------------

required_settings = {
    "DB_SERVER": DB_SERVER,
    "DB_NAME": DB_NAME,
    "DB_DRIVER": DB_DRIVER,
}

missing_settings = [
    key for key, value in required_settings.items()
    if not value
]

if missing_settings:
    raise RuntimeError(
        f"Missing database settings: {', '.join(missing_settings)}"
    )

# --------------------------------------------------
# SQL Server Connection
# --------------------------------------------------

connection_string = (
    f"DRIVER={{{DB_DRIVER}}};"
    f"SERVER={DB_SERVER};"
    f"DATABASE={DB_NAME};"
    f"Trusted_Connection={DB_TRUSTED_CONNECTION};"
    f"Encrypt={DB_ENCRYPT};"
    f"TrustServerCertificate={DB_TRUST_CERTIFICATE};"
    f"Connection Timeout={DB_CONNECTION_TIMEOUT};"
)

connection_url = URL.create(
    "mssql+pyodbc",
    query={
        "odbc_connect": connection_string
    }
)

# --------------------------------------------------
# SQLAlchemy Engine
# --------------------------------------------------

engine = create_engine(
    connection_url,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
    pool_recycle=1800,
    pool_timeout=30,
    echo=False,
)

# --------------------------------------------------
# Database Health Check
# --------------------------------------------------

def test_connection() -> bool:
    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT DB_NAME()")
            )

            database_name = result.scalar_one()

            logger.info(
                "SQL Server connection established. Database: %s",
                database_name
            )

            print("SQL Server bağlantısı başarılı!")
            print(f"Bağlanılan veritabanı: {database_name}")

            return True

    except Exception:
        logger.exception("SQL Server connection failed.")
        print("SQL Server bağlantısı başarısız. Hata detayları loglarda.")
        return False
