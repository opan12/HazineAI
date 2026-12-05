import streamlit as st
import pandas as pd
import requests
from datetime import date, timedelta

st.set_page_config(page_title="HazineAI", page_icon="📊", layout="wide")
st.title("HazineAI")
st.caption("Treasury Intelligence Platform")

api_url = st.sidebar.text_input("API adresi", "http://127.0.0.1:8000")
start_date = st.sidebar.date_input("Başlangıç tarihi", date.today() - timedelta(days=30))
end_date = st.sidebar.date_input("Bitiş tarihi", date.today())
currency = st.sidebar.selectbox("Para birimi", ["TRY", "USD", "EUR", "GBP"])

if st.button("Verileri Getir", type="primary"):
    try:
        response = requests.get(
            f"{api_url.rstrip('/')}/api/cash-flow/",
            params={
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "currency": currency,
            },
            timeout=20,
        )
        response.raise_for_status()
        result = response.json()

        c1, c2, c3 = st.columns(3)
        c1.metric("Toplam Nakit Girişi", f'{result["total_inflow"]:,.2f} {currency}')
        c2.metric("Toplam Nakit Çıkışı", f'{result["total_outflow"]:,.2f} {currency}')
        c3.metric("Net Nakit Akışı", f'{result["net_cash_flow"]:,.2f} {currency}')

        records = pd.DataFrame(result["daily_records"])
        if not records.empty:
            records["transaction_date"] = pd.to_datetime(records["transaction_date"])
            st.subheader("Günlük Nakit Akışı")
            st.line_chart(records.set_index("transaction_date")[["total_inflow", "total_outflow", "net_cash_flow"]])
            st.dataframe(records, use_container_width=True)
        else:
            st.info("Seçilen tarih aralığında veri bulunamadı.")
    except requests.RequestException as exc:
        st.error(f"API bağlantı hatası: {exc}")
