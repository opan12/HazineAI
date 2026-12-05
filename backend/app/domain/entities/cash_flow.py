from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass
class CashFlow:
    transaction_date: date
    currency: str
    total_inflow: Decimal
    total_outflow: Decimal
    net_cash_flow: Decimal
