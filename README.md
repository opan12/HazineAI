# HazineAI

HazineAI, nakit akışı verilerini API ve dashboard üzerinden sunan; CSV belgeleri üzerinde embedding, ChromaDB ve retrieval tabanlı RAG işlemleri gerçekleştiren bir treasury intelligence projesidir.

## Teknolojiler

- Python 3.11
- FastAPI
- SQL Server
- SQLAlchemy ORM/Core
- Streamlit
- Sentence Transformers
- ChromaDB
- n8n (opsiyonel TCMB veri akışı)

## Mimari

Proje Clean Architecture yaklaşımına göre katmanlanmıştır:

```text
backend/app/
├── domain/          # Entity ve repository sözleşmeleri
├── application/     # Use case ve uygulama servisleri
├── infrastructure/  # SQL Server, ChromaDB ve harici servisler
├── presentation/    # FastAPI router ve Pydantic şemaları
└── core/            # Ayarlar ve loglama
```

## Kurulum

Windows PowerShell:

```powershell
cd C:\Users\Casper\Desktop\HazineAI
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

`.env` içindeki SQL Server ayarlarını kendi ortamına göre düzenle. Gerçek secret değerlerini Git'e veya sohbet mesajlarına ekleme.

SQL Server için ODBC Driver 17 veya uyumlu bir sürücü gerekir.

## Konfigürasyon

Temel ayarlar [.env.example](.env.example) dosyasındadır:

```env
APP_NAME=HazineAI
APP_VERSION=1.0.0

DB_SERVER=DESKTOP-SU9KRL2
DB_NAME=HazineAI
DB_DRIVER=ODBC Driver 17 for SQL Server
DB_TRUSTED_CONNECTION=yes
DB_ENCRYPT=yes
DB_TRUST_SERVER_CERTIFICATE=yes
DB_CONNECTION_TIMEOUT=30

RAG_DOCUMENTS_PATH=data/documents
RAG_CHUNK_SIZE=800
RAG_CHUNK_OVERLAP=120
RAG_EMBEDDING_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
RAG_COLLECTION_NAME=hazineai_cash_flow
RAG_VECTOR_STORE_PATH=data/vector_store
RAG_TOP_K=5
```

TCMB ve n8n ayarları:

```env
TCMB_RATES_URL=https://www.tcmb.gov.tr/kurlar/today.xml
N8N_WEBHOOK_SECRET=
```

## API'yi çalıştırma

Proje kök dizininden:

```powershell
python -m uvicorn backend.app.main:app --reload --port 8000
```

Dokümantasyon ve temel endpoint'ler:

- Swagger: `http://127.0.0.1:8000/docs`
- Health: `http://127.0.0.1:8000/health`
- Cash flow: `GET /api/cash-flow/`
- Exchange rates: `GET /api/exchange-rates/`
- RAG indexing: `POST /api/rag/index/cash-flow`
- RAG query: `POST /api/rag/query`
- n8n TCMB webhook: `POST /api/integrations/n8n/tcmb-rates`

Cash flow örneği:

```text
/api/cash-flow/?start_date=2026-11-27&end_date=2026-12-02&currency=TRY
```

## Streamlit dashboard

Önce FastAPI'yi başlat. Ayrı bir terminalde:

```powershell
python -m streamlit run dashboard/app.py --server.port 8502
```

Dashboard: `http://localhost:8502`

Dashboard özellikleri:

- Nakit akışı özeti
- Günlük nakit akışı grafiği
- TCMB döviz kuru görünümü
- CSV'yi yeniden indeksleme
- RAG sorgusu ve kaynak kayıtları

## CSV ve RAG pipeline

Varsayılan belge kaynağı:

```text
data/documents/cash_flow_transactions.csv
```

Pipeline:

```text
CSV
 ↓
DocumentService
 ↓
ChunkingService
 ↓
EmbeddingService
 ↓
ChromaStore
 ↓
RagService
 ↓
FastAPI / Streamlit
```

CSV satırları belgeye dönüştürülür ve tarih, ay, kategori, alt kategori, işlem tipi ve finansal alanlar metadata olarak saklanır. Türkçe ay ve kategori ifadeleriyle metadata filtreleme desteklenir.

İndeksleme:

```text
POST /api/rag/index/cash-flow
```

Sorgu örneği:

```json
{
  "query": "Ocak ayında müşteri tahsilatı ne kadar?",
  "top_k": 5
}
```

Mevcut RAG retrieval ve yapılandırılmış özet cevap üretir. Harici bir LLM ile serbest biçimli cevap üretimi henüz zorunlu bir bileşen değildir.

## SQL Server beklentisi

Cash flow repository'si şu tabloyu bekler:

```text
dbo.cash_transactions
```

Beklenen kolonlar:

- `transaction_date`
- `currency`
- `direction` (`IN` veya `OUT`)
- `amount`

Repository sorgusu SQLAlchemy Core ile oluşturulur; Python içinde ham SQL metni kullanılmaz. Mevcut SQL Server bağlantı ayarları değiştirilmez.

TCMB kurlarının yazıldığı tablo:

```text
dbo.exchange_rates
```

## n8n entegrasyonu (opsiyonel)

n8n, TCMB XML verisini alıp HazineAI webhook'una gönderebilir. Kurulum ayrıntıları [n8n/README.md](n8n/README.md) dosyasındadır.

Endpoint:

```text
POST http://host.docker.internal:8000/api/integrations/n8n/tcmb-rates
```

Header:

```text
X-N8N-Webhook-Secret: <N8N_WEBHOOK_SECRET ile aynı değer>
```

n8n entegrasyonu kullanılmayacaksa `N8N_WEBHOOK_SECRET` boş bırakılabilir.

## Testler

```powershell
python -m pytest tests -q
```

Testler SQL Server'a bağlanmadan çalışır. Gerçek SQL Server entegrasyon testi için ayrı bir test ortamı ve güvenli bağlantı ayarları gerekir.

## Güvenlik

- `.env` dosyasını Git'e ekleme.
- API anahtarlarını veya webhook secret'larını commit etme.
- `data/` klasöründeki finansal verileri paylaşmadan önce maskele.
- `data/vector_store/` yerel ChromaDB çıktısıdır; üretimde yedekleme ve erişim politikası belirle.
- n8n webhook secret'ını yalnızca n8n ve HazineAI arasında paylaş.
- Bu proje finansal karar veya gerçek hazine işlemleri için tek başına kullanılmamalıdır.



<img width="1890" height="835" alt="image" src="https://github.com/user-attachments/assets/764c9171-7d23-4e70-9d93-78f147a0e22e" />
