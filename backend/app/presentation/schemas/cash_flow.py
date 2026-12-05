from datetime import date
from decimal import Decimal
from pydantic import BaseModel, ConfigDict


class CashFlowRecordResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    transaction_date: date
    currency: str
    total_inflow: Decimal
    total_outflow: Decimal
    net_cash_flow: Decimal


class CashFlowSummaryResponse(BaseModel):
    currency: str
    total_inflow: Decimal
    total_outflow: Decimal
    net_cash_flow: Decimal
    daily_records: list[CashFlowRecordResponse]
