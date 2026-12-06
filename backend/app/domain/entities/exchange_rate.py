from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class ExchangeRate:
    bulletin_date: date
    source: str
    currency: str
    forex_buying: Decimal
    forex_selling: Decimal
    banknote_buying: Decimal
    banknote_selling: Decimal
