from datetime import date, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.domain.entities.exchange_rate import ExchangeRate
from backend.app.domain.interfaces.exchange_rate_repository import (
    ExchangeRateRepositoryInterface,
)
from backend.app.infrastructure.database.models.exchange_rate_model import (
    ExchangeRateModel
)


class ExchangeRateRepository(ExchangeRateRepositoryInterface):

    def __init__(self, db: Session):
        self.db = db

    def upsert_rates(self, rates: list[ExchangeRate]) -> int:
        try:
            for rate in rates:
                statement = select(ExchangeRateModel).where(
                    ExchangeRateModel.bulletin_date == rate.bulletin_date,
                    ExchangeRateModel.source == rate.source,
                    ExchangeRateModel.currency == rate.currency,
                )
                existing = self.db.scalar(statement)
                if existing is None:
                    self.db.add(
                        ExchangeRateModel(
                            bulletin_date=rate.bulletin_date,
                            source=rate.source,
                            currency=rate.currency,
                            forex_buying=rate.forex_buying,
                            forex_selling=rate.forex_selling,
                            banknote_buying=rate.banknote_buying,
                            banknote_selling=rate.banknote_selling,
                            created_at=datetime.utcnow(),
                        )
                    )
                else:
                    existing.forex_buying = rate.forex_buying
                    existing.forex_selling = rate.forex_selling
                    existing.banknote_buying = rate.banknote_buying
                    existing.banknote_selling = rate.banknote_selling
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
        return len(rates)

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
            .where(
                ExchangeRateModel.currency == currency.upper()
            )
            .order_by(ExchangeRateModel.bulletin_date.desc())
        )

        return self.db.scalars(statement).all()

    def get_by_date(self, bulletin_date: date):
        statement = (
            select(ExchangeRateModel)
            .where(
                ExchangeRateModel.bulletin_date == bulletin_date
            )
            .order_by(ExchangeRateModel.currency)
        )

        return self.db.scalars(statement).all()
