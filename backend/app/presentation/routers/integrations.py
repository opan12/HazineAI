import secrets

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from backend.app.application.services.tcmb_ingestion_service import (
    TcmbIngestionService,
)
from backend.app.core.config import settings
from backend.app.domain.entities.exchange_rate import ExchangeRate
from backend.app.infrastructure.database.repositories.exchange_rate_repository import (
    ExchangeRateRepository,
)
from backend.app.infrastructure.database.session import get_db
from backend.app.presentation.schemas.tcmb_webhook_schema import (
    TcmbRatePayload,
    TcmbWebhookPayload,
    TcmbWebhookResponse,
)


router = APIRouter(prefix="/api/integrations", tags=["Integrations"])


@router.post("/n8n/tcmb-rates", response_model=TcmbWebhookResponse)
def receive_tcmb_rates_from_n8n(
    payload: TcmbWebhookPayload | TcmbRatePayload | list[TcmbRatePayload],
    webhook_secret: str | None = Header(
        default=None,
        alias="X-N8N-Webhook-Secret",
    ),
    db: Session = Depends(get_db),
) -> TcmbWebhookResponse:
    if not settings.N8N_WEBHOOK_SECRET:
        raise HTTPException(
            status_code=503,
            detail="N8N_WEBHOOK_SECRET yapılandırılmamış.",
        )
    if webhook_secret is None or not secrets.compare_digest(
        webhook_secret,
        settings.N8N_WEBHOOK_SECRET,
    ):
        raise HTTPException(status_code=401, detail="Geçersiz webhook anahtarı.")

    if isinstance(payload, TcmbWebhookPayload):
        payload_rates = payload.rates
    elif isinstance(payload, TcmbRatePayload):
        payload_rates = [payload]
    else:
        payload_rates = payload
    rates = [
        ExchangeRate(
            bulletin_date=rate.bulletin_date,
            source=rate.source,
            currency=rate.currency,
            forex_buying=rate.forex_buying,
            forex_selling=rate.forex_selling,
            banknote_buying=rate.banknote_buying or rate.forex_buying,
            banknote_selling=rate.banknote_selling or rate.forex_selling,
        )
        for rate in payload_rates
    ]
    saved_rates = TcmbIngestionService(
        ExchangeRateRepository(db)
    ).save_rates(rates)
    return TcmbWebhookResponse(saved_rates=saved_rates)
