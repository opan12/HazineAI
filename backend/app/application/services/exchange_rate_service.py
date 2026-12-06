
from datetime import date

from sqlalchemy.orm import Session

from backend.app.infrastructure.database.repositories.exchange_rate_repository import (
    ExchangeRateRepository
)


class ExchangeRateService:

    def __init__(self, db: Session):
        self.repository = ExchangeRateRepository(db)

    def get_all_rates(self):
        return self.repository.get_all()

    def get_rates_by_currency(self, currency: str):
        currency = currency.upper()

        if currency not in ("USD", "EUR"):
            raise ValueError("Desteklenmeyen para birimi.")

        return self.repository.get_by_currency(currency)

    def get_rates_by_date(self, bulletin_date: date):
        return self.repository.get_by_date(bulletin_date)
