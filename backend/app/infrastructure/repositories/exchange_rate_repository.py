
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.infrastructure.database.models.exchange_rate_model import (
    ExchangeRateModel
)


class ExchangeRateRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_all(self):
        statement = (
            select(ExchangeRateModel)
            .order_by(
                ExchangeRateModel.bulletin_date.desc(),
                ExchangeRateModel.currency
            )
        )

        return self.db.scalars(statement).all()

    def get_by_currency(self, currency: str):
        statement = (
            select(ExchangeRateModel)
            .where(ExchangeRateModel.currency == currency.upper())
            .order_by(ExchangeRateModel.bulletin_date.desc())
        )

        return self.db.scalars(statement).all()

    def get_by_date(self, bulletin_date: date):
        statement = (
            select(ExchangeRateModel)
            .where(ExchangeRateModel.bulletin_date == bulletin_date)
            .order_by(ExchangeRateModel.currency)
        )

        return self.db.scalars(statement).all()
