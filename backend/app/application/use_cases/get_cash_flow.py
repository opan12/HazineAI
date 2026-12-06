from datetime import date

from backend.app.application.services.cash_flow_service import CashFlowService
from backend.app.domain.interfaces.cash_flow_repository import (
    CashFlowRepositoryInterface,
)


class GetCashFlowUseCase:

    def __init__(self, repository: CashFlowRepositoryInterface):
        self.repository = repository
        self.service = CashFlowService()

    def execute(
        self,
        start_date: date,
        end_date: date,
        currency: str | None,
    ):
        records = self.repository.get_daily_summary(
            start_date,
            end_date,
            currency,
        )

        return self.service.create_summary(
            records,
            currency,
        )
