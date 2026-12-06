from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class ExchangeRateResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    bulletin_date: date
    source: str
    currency: str

    forex_buying: Decimal
    forex_selling: Decimal

    banknote_buying: Decimal
    banknote_selling: Decimal

    created_at: datetime