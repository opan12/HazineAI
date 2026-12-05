from fastapi import FastAPI

from backend.app.core.config import settings
from backend.app.presentation.routers import (
    cash_flow,
    exchange_rate,
    forecasting,
    health,
)

app = FastAPI(
    title=settings.APP_NAME,
    description="Treasury Intelligence Platform API",
    version=settings.APP_VERSION,
)

app.include_router(health.router)
app.include_router(cash_flow.router)
app.include_router(exchange_rate.router)
app.include_router(forecasting.router)


@app.get("/", tags=["Root"])
def root():
    return {"message": f"{settings.APP_NAME} API is running"}
