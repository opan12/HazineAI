
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
import pandas as pd
import requests

from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

from backend.app.core.config import settings


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="HazineAI | Treasury Intelligence",
    page_icon="📊",
    layout="wide",
)

st.title("HazineAI")
st.caption("Treasury Intelligence Platform")


# --------------------------------------------------
# API CONFIGURATION
# --------------------------------------------------

api_url = settings.API_BASE_URL


# --------------------------------------------------
# SIDEBAR - FILTERS
# --------------------------------------------------

st.sidebar.title("Filtreler")

start_date = st.sidebar.date_input(
    "Başlangıç tarihi",
    date.today() - timedelta(days=30),
)

end_date = st.sidebar.date_input(
    "Bitiş tarihi",
    date.today(),
)

currency = st.sidebar.selectbox(
    "Para birimi",
    ["TRY", "USD", "EUR", "GBP"],
)

get_data = st.sidebar.button(
    "Verileri Getir",
    type="primary",
    use_container_width=True,
)


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def format_amount(value, currency_code):
    amount = float(value or 0)
    return f"{amount:,.2f} {currency_code}"


def format_rate(value):
    try:
        return f"{Decimal(str(value)):,.4f} TL"
    except (InvalidOperation, TypeError, ValueError):
        return "Veri yok"


def api_get(endpoint, params=None):

    response = requests.get(
        f"{api_url.rstrip('/')}/{endpoint.lstrip('/')}",
        params=params,
        timeout=20,
    )

    response.raise_for_status()

    return response.json()


def api_post(endpoint, payload=None):

    response = requests.post(
        f"{api_url.rstrip('/')}/{endpoint.lstrip('/')}",
        json=payload,
        timeout=120,
    )

    response.raise_for_status()

    return response.json()


# --------------------------------------------------
# CASH FLOW API
# --------------------------------------------------

def get_cash_flow_data():

    return api_get(
        "/api/cash-flow/",
        params={
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "currency": currency,
        },
    )


# --------------------------------------------------
# EXCHANGE RATE API
# --------------------------------------------------

def get_exchange_rates():

    return api_get("/api/exchange-rates/")


def get_latest_rate(rates, currency_code):

    matching_rates = [
        rate
        for rate in rates
        if rate.get("currency", "").upper() == currency_code
        and float(rate.get("forex_buying") or 0) > 0
        and float(rate.get("forex_selling") or 0) > 0
    ]

    if not matching_rates:
        return None

    return max(
        matching_rates,
        key=lambda rate: rate["bulletin_date"],
    )


# --------------------------------------------------
# MAIN DASHBOARD
# --------------------------------------------------

if get_data:

    if start_date > end_date:

        st.error(
            "Başlangıç tarihi bitiş tarihinden sonra olamaz."
        )

    else:

        # ==========================================
        # CASH FLOW SUMMARY
        # ==========================================

        st.divider()
        st.subheader("Nakit Akışı Özeti")

        try:

            result = get_cash_flow_data()

            total_inflow = result["total_inflow"]
            total_outflow = result["total_outflow"]
            net_cash_flow = result["net_cash_flow"]

            currency_result = result["currency"]

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Toplam Nakit Girişi",
                format_amount(
                    total_inflow,
                    currency_result,
                ),
            )

            col2.metric(
                "Toplam Nakit Çıkışı",
                format_amount(
                    total_outflow,
                    currency_result,
                ),
            )

            col3.metric(
                "Net Nakit Akışı",
                format_amount(
                    net_cash_flow,
                    currency_result,
                ),
            )

            # ==========================================
            # DAILY CASH FLOW
            # ==========================================

            st.divider()
            st.subheader("Günlük Nakit Akışı")

            records = pd.DataFrame(
                result.get("daily_records") or []
            )

            if not records.empty:

                records["transaction_date"] = pd.to_datetime(
                    records["transaction_date"]
                )

                records = records.sort_values(
                    "transaction_date"
                )

                chart_columns = [
                    "total_inflow",
                    "total_outflow",
                    "net_cash_flow",
                ]

                chart_data = records.set_index(
                    "transaction_date"
                )[chart_columns]

                st.line_chart(chart_data)

                st.subheader("Günlük İşlem Özeti")

                st.dataframe(
                    records,
                    use_container_width=True,
                    hide_index=True,
                )

            else:

                st.info(
                    f"Seçilen tarih aralığında {currency_result} "
                    "para biriminde kayıt bulunamadı."
                )

        except requests.RequestException as exc:

            st.error(
                f"Nakit akışı API hatası: {exc}"
            )

        except (KeyError, ValueError, TypeError) as exc:

            st.error(
                f"Nakit akışı veri formatı hatası: {exc}"
            )

        # ==========================================
        # TCMB EXCHANGE RATES
        # ==========================================

        st.divider()
        st.subheader("TCMB Döviz Kurları")

        try:

            exchange_rates = get_exchange_rates()

            usd = get_latest_rate(
                exchange_rates,
                "USD",
            )

            eur = get_latest_rate(
                exchange_rates,
                "EUR",
            )

            rate_col1, rate_col2 = st.columns(2)

            # USD

            if usd:

                rate_col1.metric(
                    "USD / TRY - Döviz Alış",
                    format_rate(usd["forex_buying"]),
                )

                rate_col1.caption(
                    f"Satış: {format_rate(usd['forex_selling'])}"
                )

                rate_col1.caption(
                    f"Veri tarihi: {usd['bulletin_date']}"
                )

            else:

                rate_col1.info(
                    "USD kuru bulunamadı."
                )

            # EUR

            if eur:

                rate_col2.metric(
                    "EUR / TRY - Döviz Alış",
                    format_rate(eur["forex_buying"]),
                )

                rate_col2.caption(
                    f"Satış: {format_rate(eur['forex_selling'])}"
                )

                rate_col2.caption(
                    f"Veri tarihi: {eur['bulletin_date']}"
                )

            else:

                rate_col2.info(
                    "EUR kuru bulunamadı."
                )

            # ==========================================
            # EXCHANGE RATE TABLE
            # ==========================================

            st.subheader("Döviz Kuru Detayları")

            valid_rates = [
                rate
                for rate in exchange_rates
                if rate.get("currency", "").upper() in ["USD", "EUR"]
                and float(rate.get("forex_buying") or 0) > 0
                and float(rate.get("forex_selling") or 0) > 0
            ]

            if valid_rates:

                rate_df = pd.DataFrame(valid_rates)

                rate_df = rate_df[
                    [
                        "bulletin_date",
                        "currency",
                        "forex_buying",
                        "forex_selling",
                        "banknote_buying",
                        "banknote_selling",
                    ]
                ]

                rate_df.columns = [
                    "Veri Tarihi",
                    "Para Birimi",
                    "Döviz Alış",
                    "Döviz Satış",
                    "Banknot Alış",
                    "Banknot Satış",
                ]

                st.dataframe(
                    rate_df,
                    use_container_width=True,
                    hide_index=True,
                )

            else:

                st.info(
                    "Geçerli döviz kuru kaydı bulunamadı."
                )

        except requests.RequestException as exc:

            st.warning(
                f"TCMB kur bilgisi alınamadı: {exc}"
            )

        except (KeyError, ValueError, TypeError) as exc:

            st.error(
                f"Döviz kuru veri formatı hatası: {exc}"
            )


# --------------------------------------------------
# RAG ASSISTANT
# --------------------------------------------------

st.divider()
st.subheader("Finansal Doküman Asistanı")
st.caption(
    "cash_flow_transactions.csv içindeki benzer finansal kayıtları arayın."
)

rag_query = st.text_area(
    "Sorunuz",
    placeholder="Örneğin: Müşteri tahsilatları hangi aylarda gerçekleşti?",
    height=90,
)

rag_col1, rag_col2 = st.columns([1, 1])
index_documents = rag_col1.button(
    "CSV'yi yeniden indeksle",
    use_container_width=True,
)
query_documents = rag_col2.button(
    "RAG ile ara",
    type="primary",
    use_container_width=True,
)

if index_documents:
    try:
        index_result = api_post("/api/rag/index/cash-flow")
        st.success(
            f"{index_result['indexed_chunks']} chunk başarıyla indekslendi."
        )
    except requests.RequestException as exc:
        st.error(f"RAG indeksleme API hatası: {exc}")
    except (KeyError, ValueError, TypeError) as exc:
        st.error(f"RAG indeksleme yanıtı hatalı: {exc}")

if query_documents:
    if not rag_query.strip():
        st.warning("Lütfen bir soru girin.")
    else:
        try:
            rag_result = api_post(
                "/api/rag/query",
                {"query": rag_query.strip(), "top_k": 5},
            )
            results = rag_result.get("results", [])
            if rag_result.get("answer"):
                st.success(rag_result["answer"])
            if not results:
                st.info("Benzer finansal kayıt bulunamadı.")
            else:
                st.markdown("**Bulunan kaynaklar**")
                for index, result in enumerate(results, start=1):
                    metadata = result.get("metadata", {})
                    source = metadata.get("file_name", "Bilinmeyen kaynak")
                    row_number = metadata.get("row_number", "-")
                    distance = result.get("distance", 0)
                    with st.expander(
                        f"{index}. {source} | CSV satırı: {row_number} "
                        f"| uzaklık: {distance:.4f}"
                    ):
                        st.text(result.get("content", ""))
        except requests.RequestException as exc:
            st.error(f"RAG sorgu API hatası: {exc}")
        except (KeyError, ValueError, TypeError) as exc:
            st.error(f"RAG sorgu yanıtı hatalı: {exc}")


# --------------------------------------------------
# LOCAL AGENT AND HUMAN APPROVAL
# --------------------------------------------------

st.divider()
st.subheader("Yerel Finans Agent'ı")
agent_query = st.text_input(
    "Agent isteği",
    value="Seçilen tarih aralığının nakit akışını analiz et.",
)
run_agent = st.button("Agent ile analiz et", use_container_width=True)

if run_agent:
    try:
        st.session_state["agent_result"] = api_post(
            "/api/agent/cash-flow",
            {
                "query": agent_query,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "currency": currency,
            },
        )
    except requests.RequestException as exc:
        st.error(f"Agent API hatası: {exc}")

agent_result = st.session_state.get("agent_result")
if agent_result:
    agent_state = agent_result.get("state", {})
    if agent_state.get("response"):
        st.info(agent_state["response"])
    if agent_state.get("analysis") or agent_state.get("risk"):
        reason_col, risk_col = st.columns(2)
        with reason_col:
            st.markdown("**Analiz verileri**")
            st.json(agent_state.get("analysis", {}))
        with risk_col:
            st.markdown("**Risk kararı ve gerekçesi**")
            st.json(agent_state.get("risk", {}))
    if agent_result.get("approval_id"):
        st.warning("Yüksek riskli sonuç için insan onayı gerekiyor.")
        if st.button("Sonucu onayla", type="primary"):
            try:
                st.session_state["agent_result"] = api_post(
                    f"/api/agent/approvals/{agent_result['approval_id']}"
                )
                st.rerun()
            except requests.RequestException as exc:
                st.error(f"Onay API hatası: {exc}")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "HazineAI | Treasury Intelligence Platform"
)

st.caption(
    "Finansal veriler SQL Server üzerinden, "
    "döviz kurları TCMB verileri üzerinden sunulmaktadır."
)
