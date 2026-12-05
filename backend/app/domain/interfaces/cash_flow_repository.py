from abc import ABC, abstractmethod
from datetime import date
from backend.app.domain.entities.cash_flow import CashFlow


class CashFlowRepositoryInterface(ABC):
    @abstractmethod
    def get_daily_summary(
        self, start_date: date, end_date: date, currency: str | None
    ) -> list[CashFlow]:
        raise NotImplementedError
