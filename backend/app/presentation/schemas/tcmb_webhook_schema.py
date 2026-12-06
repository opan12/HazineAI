from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field


class TcmbRatePayload(BaseModel):
    bulletin_date: date
    source: str = Field(default="TCMB", max_length=20)
    currency: Literal["USD", "EUR"]
    forex_buying: Decimal = Field(ge=0)
    forex_selling: Decimal = Field(ge=0)
    banknote_buying: Decimal | None = Field(default=None, ge=0)
    banknote_selling: Decimal | None = Field(default=None, ge=0)


class TcmbWebhookPayload(BaseModel):
    rates: list[TcmbRatePayload] = Field(min_length=1)


class TcmbWebhookResponse(BaseModel):
    saved_rates: int
