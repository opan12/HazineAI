# HazineAI

HazineAI, SQL Server üzerindeki hazine verilerini analiz eden yerel bir treasury intelligence uygulamasıdır. FastAPI backend, Streamlit dashboard, Ollama, RAG ve kontrollü MCP araçları içerir.

## Özellikler

- SQL Server üzerinden nakit akışı analizi
- Finansal analiz ve risk agent'ları
- Negatif nakit akışında insan onayı
- Kalıcı onay kayıtları: `dbo.agent_pending_approvals`
- Ollama `llama3.2` ile yerel LLM bağlantısı
- CSV tabanlı embedding ve ChromaDB RAG
- Tekrarlı RAG kayıtlarını temizleme ve finansal özet
- Pydantic validation ve prompt injection guardrail
- Yerel MCP server
- Streamlit dashboard

## Mimari

```text
Streamlit Dashboard :8501 -> FastAPI :8000 -> SQL Server HazineAI
                                      -> Ollama :11434
                                      -> ChromaDB RAG
MCP Server :8765 (yalnızca 127.0.0.1)
```

```text
backend/app/domain/          Domain entity ve repository sözleşmeleri
backend/app/application/     Agent, service ve use case katmanı
backend/app/infrastructure/  SQL Server, ChromaDB, Ollama ve MCP
backend/app/presentation/    FastAPI router ve Pydantic şemaları
dashboard/                   Streamlit arayüzü
scripts/                     Yerel çalıştırma betikleri
tests/unit/                  Unit testler
```

## Gereksinimler

- Windows
- Python 3.11
- SQL Server
- `ODBC Driver 17 for SQL Server`
- Ollama

## Kurulum

```powershell
cd C:\Users\Casper\Desktop\HazineAI_
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Ollama modeli:

```powershell
$ollama = "C:\Users\Casper\AppData\Local\Programs\Ollama\ollama.exe"
& $ollama pull llama3.2
& $ollama list
```

Ollama zaten çalışıyorsa tekrar `ollama serve` çalıştırma. `bind` hatası servisin zaten açık olduğunu gösterir.

## Konfigürasyon

Temel ayarlar [`.env.example`](.env.example) dosyasındadır. Gerçek [`.env`](.env) dosyası commit edilmemelidir.

```env
API_BASE_URL=http://127.0.0.1:8000
DB_SERVER=DESKTOP-SU9KRL2
DB_NAME=HazineAI
DB_DRIVER=ODBC Driver 17 for SQL Server
DB_TRUSTED_CONNECTION=yes
DB_ENCRYPT=yes
DB_TRUST_SERVER_CERTIFICATE=yes
DB_CONNECTION_TIMEOUT=30
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=llama3.2
OLLAMA_TIMEOUT=60
APPROVAL_STORE_BACKEND=sqlserver
APPROVAL_STORE_TABLE=agent_pending_approvals
MCP_HOST=127.0.0.1
MCP_PORT=8765
```

## Çalıştırma

### FastAPI

Bir PowerShell penceresinde:

```powershell
.\scripts\run_local.ps1
```

API: <http://127.0.0.1:8000>

Swagger: <http://127.0.0.1:8000/docs>

Health: <http://127.0.0.1:8000/health>

### Streamlit dashboard

İkinci PowerShell penceresinde:

```powershell
streamlit run dashboard\app.py --server.address 127.0.0.1 --server.port 8501
```

Dashboard: <http://127.0.0.1:8501>

Dashboard özellikleri:

- Nakit akışı ve döviz kuru görüntüleme
- CSV yeniden indeksleme
- RAG sorgusu ve kaynak kayıtları
- Yerel finans agent analizi
- Risk gerekçesi görüntüleme
- Yüksek riskli sonuçlarda insan onayı

### MCP server

Üçüncü PowerShell penceresinde:

```powershell
.\scripts\run_mcp_local.ps1
```

MCP yalnızca `127.0.0.1:8765` üzerinde çalışır. Bu script grafik arayüz açmaz; MCP istemcilerinin bağlandığı yerel protokol sunucusudur.

## Agent ve insan onayı

```text
İstek -> Guardrail -> SQL Server sorgusu -> Finansal analiz -> Risk analizi -> Gerekçeli yanıt
```

`net_cash_flow < 0` olduğunda risk `high` kabul edilir. API onay ID'si döndürür ve dashboard'da **Sonucu onayla** butonu görünür.

```text
POST /api/agent/cash-flow
POST /api/agent/approvals/{approval_id}
```

Onay kayıtları SQL Server'daki `dbo.agent_pending_approvals` tablosunda tutulur. API yeniden başlasa da bekleyen onay kaybolmaz.

## RAG

Varsayılan CSV:

```text
data/documents/cash_flow_transactions.csv
```

Pipeline:

```text
CSV -> DocumentService -> ChunkingService -> EmbeddingService -> ChromaStore -> RagService
```

Dashboard'da önce **CSV'yi yeniden indeksle**, ardından **RAG ile ara** kullanılabilir.

```text
POST /api/rag/index/cash-flow
POST /api/rag/query
```

Örnek istek:

```json
{
  "query": "müşteri tahsilat",
  "top_k": 5
}
```

RAG aynı `transaction_id` kayıtlarını tekilleştirir ve benzer kayıtlar için toplam giriş, çıkış ve net nakit akışı özeti üretir.

## SQL Server tabloları

Cash flow repository'si şu tabloyu bekler:

```text
dbo.cash_transactions
```

Beklenen kolonlar: `transaction_date`, `currency`, `direction` (`IN`/`OUT`) ve `amount`.

İnsan onayı tablosu:

```text
dbo.agent_pending_approvals
```

SQL sorguları SQLAlchemy Core/ORM API ile oluşturulur.

## Testler

```powershell
.\.venv\Scripts\python.exe -m pytest tests\unit -q
```

Testler gerçek SQL Server'a veya Ollama'ya bağlanmadan çalışır. Son doğrulamada **29 unit test başarılıdır**.
<img width="1548" height="860" alt="image" src="https://github.com/user-attachments/assets/5bf4c1fd-ce26-412b-8665-144c33b7171c" />
<img width="1162" height="757" alt="image" src="https://github.com/user-attachments/assets/d708b42d-3df0-4a48-9a68-7e3e97a97929" />
<img width="1580" height="753" alt="image" src="https://github.com/user-attachments/assets/1e2e6a65-b2b9-4365-8226-546a360ab6c9" />


