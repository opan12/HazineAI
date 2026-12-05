from fastapi import APIRouter

router = APIRouter(prefix="/api/forecasting", tags=["Forecasting"])


@router.get("/status")
def forecasting_status():
    return {
        "status": "not_implemented",
        "message": "Tahminleme modülü sonraki geliştirme adımında eklenecek."
    }
