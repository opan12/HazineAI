
import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[3]

load_dotenv(PROJECT_ROOT / ".env")


class Settings:

    # Application
    APP_NAME: str = os.getenv("APP_NAME", "HazineAI")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")

    # API
    API_BASE_URL: str = os.getenv(
        "API_BASE_URL",
        "http://127.0.0.1:8000"
    )

    TCMB_RATES_URL: str = os.getenv(
        "TCMB_RATES_URL",
        "https://www.tcmb.gov.tr/kurlar/today.xml"
    )
    N8N_WEBHOOK_SECRET: str = os.getenv("N8N_WEBHOOK_SECRET", "")

    # Database - SQL Server
    DB_SERVER: str = os.getenv("DB_SERVER", "DESKTOP-SU9KRL2")
    DB_NAME: str = os.getenv("DB_NAME", "HazineAI")
    DB_DRIVER: str = os.getenv(
        "DB_DRIVER",
        "ODBC Driver 17 for SQL Server"
    )

    DB_TRUSTED_CONNECTION: str = os.getenv(
        "DB_TRUSTED_CONNECTION", "yes"
    )

    DB_ENCRYPT: str = os.getenv("DB_ENCRYPT", "yes")

    DB_TRUST_SERVER_CERTIFICATE: str = os.getenv(
        "DB_TRUST_SERVER_CERTIFICATE", "yes"
    )

    DB_CONNECTION_TIMEOUT: int = int(
        os.getenv("DB_CONNECTION_TIMEOUT", "30")
    )

    # RAG document processing
    RAG_DOCUMENTS_PATH: str = os.getenv(
        "RAG_DOCUMENTS_PATH", "data/documents"
    )
    RAG_CHUNK_SIZE: int = int(os.getenv("RAG_CHUNK_SIZE", "800"))
    RAG_CHUNK_OVERLAP: int = int(os.getenv("RAG_CHUNK_OVERLAP", "120"))
    RAG_EMBEDDING_MODEL: str = os.getenv(
        "RAG_EMBEDDING_MODEL", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    )
    RAG_COLLECTION_NAME: str = os.getenv(
        "RAG_COLLECTION_NAME", "hazineai_cash_flow"
    )
    RAG_VECTOR_STORE_PATH: str = os.getenv(
        "RAG_VECTOR_STORE_PATH", "data/vector_store"
    )
    RAG_TOP_K: int = int(os.getenv("RAG_TOP_K", "5"))


settings = Settings()
