
from fastapi import FastAPI

from backend.app.core.config import settings
from backend.app.core.logging_config import configure_logging

from backend.app.presentation.routers.cash_flow import router as cash_flow_router
from backend.app.presentation.routers.exchange_rate import router as exchange_rate_router
from backend.app.presentation.routers.forecasting import router as forecasting_router
from backend.app.presentation.routers.health import router as health_router
from backend.app.presentation.routers.integrations import router as integrations_router
from backend.app.presentation.routers.rag import router as rag_router
from backend.app.presentation.routers.agent import router as agent_router


configure_logging()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="HazineAI - Treasury Intelligence Platform"
)

# API Router kayıtları
app.include_router(health_router)
app.include_router(cash_flow_router)
app.include_router(forecasting_router)
app.include_router(exchange_rate_router)
app.include_router(rag_router)
app.include_router(integrations_router)
app.include_router(agent_router)


@app.get("/")
def root():
    return {
        "application": settings.APP_NAME,
        "status": "running"
    }
