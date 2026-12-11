



















streamlit run dashboard\app.py --server.address 127.0.0.1










$ErrorActionPreference = "Stop"

# MCP yalnızca yerel makineden erişilebilir.
& ".\.venv\Scripts\python.exe" -m backend.app.infrastructure.mcp.server
