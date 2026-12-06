from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.app.infrastructure.database.session import get_db
from backend.app.application.services.exchange_rate_service import (
    ExchangeRateService
)
from backend.app.presentation.schemas.exchange_rate_schema import (
    ExchangeRateResponse
)


router = APIRouter(
    prefix="/api/exchange-rates",
    tags=["Exchange Rates"]
)


@router.get("/", response_model=list[ExchangeRateResponse])
def get_exchange_rates(
    currency: str | None = Query(default=None),
    bulletin_date: date | None = Query(default=None),
    db: Session = Depends(get_db)
):
    service = ExchangeRateService(db)

    try:
        if currency:
            return service.get_rates_by_currency(currency)

        if bulletin_date:
            return service.get_rates_by_date(bulletin_date)

        return service.get_all_rates()

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc