from fastapi import APIRouter, HTTPException
from backend.app.infrastructure.external_services.tcmb_service import get_tcmb_rates

router = APIRouter(prefix="/api/exchange-rates", tags=["Exchange Rates"])


@router.get("/")
def exchange_rates():
    try:
        return get_tcmb_rates()
    except Exception as exc:
        raise HTTPException(status_code=502, detail="TCMB kur verisi alınamadı.") from exc
