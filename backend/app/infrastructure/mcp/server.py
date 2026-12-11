from __future__ import annotations

from datetime import date
from typing import Literal

from backend.app.infrastructure.repositories.cash_flow_repository import (
    CashFlowRepository,
)
from backend.app.core.config import settings

try:
    from mcp.server import MCPServer
except ImportError as exc:  # pragma: no cover - exercised in deployment environment
    raise RuntimeError(
        "MCP server için requirements.txt içindeki mcp[cli] paketini kurun."
    ) from exc


mcp = MCPServer("HazineAI Treasury Tools")


@mcp.tool()
def get_cash_flow(
    start_date: date,
    end_date: date,
    currency: Literal["TRY", "USD", "EUR", "GBP"] = "TRY",
) -> dict[str, object]:
    """Return a validated cash-flow summary for one currency and date range."""
    from backend.app.application.use_cases.get_cash_flow import GetCashFlowUseCase

    use_case = GetCashFlowUseCase(CashFlowRepository())
    return use_case.execute_tool(
        {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "currency": currency,
        }
    )


if __name__ == "__main__":
    mcp.run(
        "streamable-http",
        host=settings.MCP_HOST,
        port=settings.MCP_PORT,
    )
