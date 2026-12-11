from datetime import date

from backend.app.application.agents.state import AgentRequest
from backend.app.application.use_cases.get_cash_flow import CashFlowQuery
from backend.app.infrastructure.approvals.store import ApprovalStore


def test_approval_store_survives_new_store_instance(tmp_path):
    path = tmp_path / "approvals.sqlite3"
    request = AgentRequest(
        query="Negatif nakit akışı",
        user_id="treasury-user",
        cash_flow=CashFlowQuery(
            start_date=date(2026, 11, 28),
            end_date=date(2026, 11, 28),
            currency="TRY",
        ),
    )

    ApprovalStore(path).save("approval-1", request)

    restored = ApprovalStore(path).pop("approval-1")

    assert restored == request
    assert ApprovalStore(path).pop("approval-1") is None
