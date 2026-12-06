# TCMB → HazineAI n8n akışı

Mevcut akış:

```text
Schedule Trigger → HTTP Request (TCMB today.xml) → Code (JSON dönüştürme)
→ HTTP Request (HazineAI webhook)
```

## Son HTTP Request ayarları

- Method: `POST`
- URL: `http://host.docker.internal:8000/api/integrations/n8n/tcmb-rates`
- Header:
  - `X-N8N-Webhook-Secret: {{$env.HAZINEAI_N8N_WEBHOOK_SECRET}}`
- Content-Type: `application/json`

Gönderilebilecek gövde biçimleri:

```json
{
  "rates": [
    {
      "bulletin_date": "2026-12-06",
      "source": "TCMB",
      "currency": "USD",
      "forex_buying": 42.10,
      "forex_selling": 42.20,
      "banknote_buying": 42.00,
      "banknote_selling": 42.30
    }
  ]
}
```

veya n8n Code node’unun ürettiği doğrudan liste:

```json
[
  {
    "bulletin_date": "2026-12-06",
    "source": "TCMB",
    "currency": "USD",
    "forex_buying": 42.10,
    "forex_selling": 42.20
  }
]
```

HazineAI tarafında `banknote_*` alanları gönderilmezse forex değerleriyle doldurulur.
Webhook anahtarı HazineAI `.env` içindeki `N8N_WEBHOOK_SECRET` ile aynı olmalıdır.
