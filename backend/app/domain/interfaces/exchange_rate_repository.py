from abc import ABC, abstractmethod

from backend.app.domain.entities.exchange_rate import ExchangeRate


class ExchangeRateRepositoryInterface(ABC):
    @abstractmethod
    def upsert_rates(self, rates: list[ExchangeRate]) -> int:
        raise NotImplementedError
