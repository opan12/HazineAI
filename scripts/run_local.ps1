$ErrorActionPreference = "Stop"

# Yerel kullanım: Uvicorn yalnızca loopback adresine bağlanır.
& ".\.venv\Scripts\python.exe" -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
