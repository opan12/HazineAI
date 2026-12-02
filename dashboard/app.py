
import streamlit as st
import pandas as pd
from datetime import date, timedelta

from database.read_data import get_daily_cash_summary

st.set_page_config(
    page_title="HazineAI - Treasury Dashboard",
    page_icon="💰",
    layout="wide"
)

st.title("HazineAI")
st.subheader("Treasury Intelligence Platform")

st.caption("Finansal nakit akışı ve hazine yönetim paneli")

# Tarih filtreleri
col1, col2 = st.columns(2)

with col1:
    start_date = st.date_input(
        "Başlangıç tarihi",
        value=date(2026, 11, 27)
    )

with col2:
    end_date = st.date_input(
        "Bitiş tarihi",
        value=date(2026, 12, 2)
    )

currency = st.selectbox(
    "Para birimi",
    ["TRY", "USD", "EUR", "GBP"]
)

st.divider()

# Veritabanından veri çek
try:
    if start_date > end_date:
        st.error("Başlangıç tarihi bitiş tarihinden sonra olamaz.")
        st.stop()

    dataframe = get_daily_cash_summary(
        start_date=start_date,
        end_date=end_date,
        currency=currency
    )

    if dataframe.empty:
        st.warning("Seçilen tarih aralığında veri bulunamadı.")
        st.stop()

    # Finansal hesaplamalar
    total_inflow = dataframe["total_inflow"].sum()
    total_outflow = dataframe["total_outflow"].sum()
    net_cash_flow = dataframe["net_cash_flow"].sum()

    # KPI kartları
    st.subheader("Nakit Akışı Özeti")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Toplam Nakit Girişi",
        f"{total_inflow:,.2f} {currency}"
    )

    col2.metric(
        "Toplam Nakit Çıkışı",
        f"{total_outflow:,.2f} {currency}"
    )

    col3.metric(
        "Net Nakit Akışı",
        f"{net_cash_flow:,.2f} {currency}"
    )

    st.divider()

    # Grafik
    st.subheader("Günlük Nakit Hareketleri")

    chart_data = dataframe.set_index("transaction_date")[
        ["total_inflow", "total_outflow"]
    ]

    st.bar_chart(chart_data)

    st.subheader("Günlük Net Nakit Akışı")

    st.line_chart(
        dataframe.set_index("transaction_date")["net_cash_flow"]
    )

    # Veri tablosu
    with st.expander("Detaylı günlük nakit verileri"):
        st.dataframe(
            dataframe,
            use_container_width=True,
            hide_index=True
        )

    st.caption(
        f"Veri kaynağı: SQL Server | "
        f"Sonuç sayısı: {len(dataframe)}"
    )

except ValueError as error:
    st.error(str(error))

except Exception:
    st.error(
        "Finansal veriler yüklenirken bir hata oluştu. "
        "Lütfen bağlantı ve tarih filtrelerini kontrol edin."
    )
