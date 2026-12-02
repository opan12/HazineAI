HazineAI

# HazineAI – Treasury Intelligence Platform

**HazineAI**, finansal nakit akışının izlenmesi, döviz kurlarının takip edilmesi ve hazine yönetimi süreçlerinin veri odaklı analiz edilmesi amacıyla geliştirilen bir Treasury Intelligence Platform projesidir.

Proje; finansal veri entegrasyonu, veri analizi, tahminleme ve karar destek mekanizmalarını tek bir platform altında birleştirmeyi hedeflemektedir.

## 🎯 Project Overview

HazineAI, hazine yönetimi süreçlerinde kullanılan finansal verileri merkezi bir yapıda toplayarak anlamlı analizlere dönüştürmeyi amaçlar.

Projenin temel hedefleri:

- Günlük nakit giriş ve çıkışlarının izlenmesi
- Net nakit akışının hesaplanması
- Döviz kurlarının TCMB üzerinden alınması
- Finansal KPI'ların oluşturulması
- Nakit akış verilerinin görselleştirilmesi
- İlerleyen aşamalarda yapay zekâ destekli tahminleme ve anomali tespiti yapılması

## 🛠️ Technologies

| Technology | Usage |
|---|---|
| Python | Backend and data processing |
| Microsoft SQL Server | Financial data storage |
| SQLAlchemy | Database connection |
| PyODBC | SQL Server connectivity |
| Pandas | Data analysis and manipulation |
| NumPy | Numerical operations |
| Streamlit | Interactive dashboard |
| Plotly | Data visualization |
| FastAPI | Planned backend API |
| Scikit-learn | Planned machine learning models |
| Statsmodels | Planned time series analysis |
| SHAP | Planned model explainability |

## 🏗️ Project Structure

```text
HazineAI/
│
├── backend/
│   └── # Backend API development
│
├── dashboard/
│   └── app.py
│
├── database/
│   ├── database.py
│   ├── read_data.py
│   └── tcmb.py
│
├── data/
│
├── ml/
│   └── # Machine learning modules
│
├── notebooks/
│
├── tests/
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 📊 Current Features

### 1. SQL Server Integration

- Microsoft SQL Server bağlantısı
- Finansal verilerin veritabanından okunması
- Parametreli SQL sorguları
- Tarih ve para birimine göre filtreleme
- Günlük nakit akışı verilerinin gruplanması

### 2. TCMB Exchange Rate Integration

TCMB günlük XML veri kaynağı kullanılarak döviz kurları alınmaktadır.

Desteklenen para birimleri:

- USD
- EUR

Alınan veriler:

- Forex buying rate
- Forex selling rate
- Currency unit
- Publication date

**Note:** TCMB tarafından yayımlanan günlük gösterge niteliğindeki kurlar kullanılmaktadır. Bu veriler anlık piyasa fiyatları değildir.

### 3. Financial Dashboard

Streamlit üzerinden geliştirilen dashboard ile:

- Günlük nakit girişleri
- Günlük nakit çıkışları
- Net nakit akışı
- Tarih aralığı filtreleme
- Para birimi filtreleme
- Finansal veri görselleştirme

özellikleri sunulmaktadır.

## 💰 Financial Calculation

Net cash flow calculation:

```python
net_cash_flow = total_inflow - total_outflow
```

Daily closing balance:

```python
closing_balance = (
    opening_balance
    + total_inflow
    - total_outflow
)
```

Bu hesaplamalar finansal verilerin analiz edilmesinde temel göstergeler olarak kullanılmaktadır.

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/HazineAI.git
```

```bash
cd HazineAI
```

### 2. Create virtual environment

```bash
python -m venv venv
```

### 3. Activate virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure environment variables

Project root directory içerisinde `.env` dosyası oluşturun.

Örnek:

```dotenv
DB_SERVER=YOUR_SQL_SERVER
DB_NAME=HazineAI
DB_DRIVER=ODBC Driver 17 for SQL Server
DB_TRUSTED_CONNECTION=yes
DB_ENCRYPT=yes
DB_TRUST_SERVER_CERTIFICATE=yes
DB_CONNECTION_TIMEOUT=30
```

SQL Server bağlantı ayarlarınızı kendi ortamınıza göre düzenleyin.

Windows Authentication kullanıldığında SQL Server erişim yetkilerinin ilgili Windows kullanıcısına verilmesi gerekir.

### 6. Run the dashboard

```bash
python -m streamlit run dashboard/app.py --server.port 8502
```

Dashboard:

```text
http://localhost:8502
```

## 🔮 Planned Features

- FastAPI backend development
- Automated financial data pipelines
- Cash flow forecasting (7, 30 and 90 days)
- Machine learning-based anomaly detection
- Scenario analysis
- Model performance evaluation
- MAE, RMSE and MAPE metrics
- Backtesting and data leakage checks
- SHAP-based model explainability
- AI-powered financial analyst

## 🔐 Security Notes

- Environment variables are stored in `.env`.
- Sensitive configuration files should not be committed.
- SQL queries use parameterized inputs.
- Financial data access should follow the principle of least privilege.
- Demo data should not be interpreted as real financial or banking data.

<img width="1890" height="835" alt="image" src="https://github.com/user-attachments/assets/764c9171-7d23-4e70-9d93-78f147a0e22e" />
