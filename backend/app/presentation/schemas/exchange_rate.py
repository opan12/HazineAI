from decimal import Decimal
from pydantic import BaseModel


class ExchangeRateResponse(BaseModel):
    currency: str
    forex_buying: Decimal
    forex_selling: Decimal
