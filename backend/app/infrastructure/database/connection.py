from urllib.parse import quote_plus
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

from backend.app.core.config import settings


def get_engine() -> Engine:
    connection_string = (
        f"DRIVER={{{settings.DB_DRIVER}}};"
        f"SERVER={settings.DB_SERVER};"
        f"DATABASE={settings.DB_NAME};"
        f"Trusted_Connection={settings.DB_TRUSTED_CONNECTION};"
        f"Encrypt={settings.DB_ENCRYPT};"
        f"TrustServerCertificate={settings.DB_TRUST_SERVER_CERTIFICATE};"
    )
    return create_engine(
        "mssql+pyodbc:///?odbc_connect=" + quote_plus(connection_string),
        pool_pre_ping=True,
        connect_args={"timeout": settings.DB_CONNECTION_TIMEOUT},
    )


engine = get_engine()
