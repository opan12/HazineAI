from datetime import date, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query

from backend.app.application.use_cases.get_cash_flow import GetCashFlowUseCase
from backend.app.infrastructure.repositories.cash_flow_repository import CashFlowRepository
from backend.app.presentation.schemas.cash_flow import CashFlowSummaryResponse

router = APIRouter(prefix="/api/cash-flow", tags=["Cash Flow"])


def get_cash_flow_use_case() -> GetCashFlowUseCase:
    return GetCashFlowUseCase(CashFlowRepository())


@router.get("/", response_model=CashFlowSummaryResponse)
def get_cash_flow(
    start_date: date = Query(default_factory=lambda: date.today() - timedelta(days=30)),
    end_date: date = Query(default_factory=date.today),
    currency: str | None = Query(default="TRY", pattern="^(TRY|USD|EUR|GBP)$"),
    use_case: GetCashFlowUseCase = Depends(get_cash_flow_use_case),
):
    if start_date > end_date:
        raise HTTPException(status_code=400, detail="Başlangıç tarihi bitiş tarihinden sonra olamaz.")
    if (end_date - start_date).days > 366:
        raise HTTPException(status_code=400, detail="Tarih aralığı en fazla 366 gün olabilir.")

    return use_case.execute(start_date, end_date, currency)
