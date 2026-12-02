
import streamlit as st
import pandas as pd
from datetime import date

from database.read_data import get_daily_cash_summary


# 1. Sayfa ayarları
st.set_page_config(
    page_title="HazineAI",
    page_icon="💰",
    layout="wide"
)


# 2. Başlık
st.title("HazineAI")
st.subheader("Treasury Intelligence Platform")

st.caption("Finansal nakit akışı ve hazine yönetim paneli")


# 3. Tarih filtreleri
st.sidebar.header("Filtreler")

start_date = st.sidebar.date_input(
    "Başlangıç tarihi",
    value=date(2026, 11, 27)
)

end_date = st.sidebar.date_input(
    "Bitiş tarihi",
    value=date(2026, 12, 2)
)

currency = st.sidebar.selectbox(
    "Para birimi",
    ["TRY", "USD", "EUR", "GBP"]
)


# 4. Tarih kontrolü
if start_date > end_date:
    st.error("Başlangıç tarihi bitiş tarihinden sonra olamaz.")
    st.stop()


# 5. SQL Server üzerinden verileri getir
try:

    dataframe = get_daily_cash_summary(
        start_date=start_date,
        end_date=end_date,
        currency=currency
    )

    if dataframe.empty:
        st.warning("Seçilen tarih aralığında veri bulunamadı.")
        st.stop()


    # 6. Finansal hesaplamalar
    total_inflow = dataframe["total_inflow"].sum()

    total_outflow = dataframe["total_outflow"].sum()

    net_cash_flow = total_inflow - total_outflow


    # 7. KPI kartları
    st.divider()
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


    # 8. Günlük nakit hareketleri grafiği
    st.divider()
    st.subheader("Günlük Nakit Hareketleri")

    chart_data = dataframe.set_index("transaction_date")[
        ["total_inflow", "total_outflow"]
    ]

    st.bar_chart(chart_data)


    # 9. Net nakit akışı grafiği
    st.subheader("Günlük Net Nakit Akışı")

    net_chart = dataframe.set_index("transaction_date")[
        ["net_cash_flow"]
    ]

    st.line_chart(net_chart)


    # 10. Detaylı veriler
    st.divider()
    st.subheader("Günlük Finansal Veriler")

    st.dataframe(
        dataframe,
        width="stretch",
        hide_index=True
    )


    # 11. Veri bilgisi
    st.caption(
        f"Veri kaynağı: SQL Server | "
        f"Kayıt sayısı: {len(dataframe)} | "
        f"Para birimi: {currency}"
    )


except ValueError as error:

    st.error(str(error))


except Exception:

    st.error(
        "Veriler alınırken hata oluştu. "
        "SQL Server bağlantısını kontrol edin."
    )
