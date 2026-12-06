from backend.app.domain.entities.exchange_rate import ExchangeRate
from backend.app.domain.interfaces.exchange_rate_repository import (
    ExchangeRateRepositoryInterface,
)


class TcmbIngestionService:
    def __init__(self, repository: ExchangeRateRepositoryInterface):
        self.repository = repository

    def save_rates(self, rates: list[ExchangeRate]) -> int:
        if not rates:
            raise ValueError("En az bir TCMB kuru gönderilmelidir.")
        return self.repository.upsert_rates(rates)
