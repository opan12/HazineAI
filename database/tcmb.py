
import logging
from datetime import date
from decimal import Decimal

import pandas as pd
import streamlit as st

from database.read_data import get_daily_cash_summary
from database.tcmb import get_tcmb_rates


# --------------------------------------------------
# SAYFA AYARLARI
# --------------------------------------------------

st.set_page_config(
    page_title="HazineAI - Treasury Intelligence",
    page_icon="💰",
    layout="wide"
)

logger = logging.getLogger("hazineai.dashboard")


# --------------------------------------------------
# TCMB VERİSİ
# --------------------------------------------------

@st.cache_data(ttl=1800, show_spinner=False)
def load_tcmb_rates():
    return get_tcmb_rates()


def format_money(value, currency):
    if value is None:
        value = Decimal("0")

    return f"{value:,.2f} {currency}"


# --------------------------------------------------
# BAŞLIK
# --------------------------------------------------

st.title("HazineAI")
st.subheader("Treasury Intelligence Platform")

st.caption(
    "Finansal nakit akışı ve hazine yönetim paneli"
)

st.divider()


# --------------------------------------------------
# TCMB DÖVİZ KURLARI
# --------------------------------------------------

st.header("Güncel Döviz Kurları")

try:
    tcmb_data = load_tcmb_rates()

    st.caption(
        f"Veri kaynağı: TCMB | Veri tarihi: {tcmb_data['date']}"
    )

    usd = next(
        (
            item for item in tcmb_data["rates"]
            if item["currency"] == "USD"
        ),
        None
    )

    eur = next(
        (
            item for item in tcmb_data["rates"]
            if item["currency"] == "EUR"
        ),
        None
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### USD / TRY")

        if usd:
            st.metric(
                "Döviz Alış",
                f"{usd['forex_buying']:,.4f} TL"
            )

            st.metric(
                "Döviz Satış",
                f"{usd['forex_selling']:,.4f} TL"
            )
        else:
            st.warning("USD kuru bulunamadı.")

    with col2:
        st.markdown("### EUR / TRY")

        if eur:
            st.metric(
                "Döviz Alış",
                f"{eur['forex_buying']:,.4f} TL"
            )

            st.metric(
                "Döviz Satış",
                f"{eur['forex_selling']:,.4f} TL"
            )
        else:
            st.warning("EUR kuru bulunamadı.")

except Exception as error:
    logger.error(
        "TCMB data loading failed: %s",
        type(error).__name__
    )

    st.warning(
        "TCMB verileri şu anda alınamadı. "
        "Daha sonra tekrar deneyebilirsiniz."
    )


st.divider()


# --------------------------------------------------
# NAKİT AKIŞI FİLTRELERİ
# --------------------------------------------------

st.header("Nakit Yönetimi")

col1, col2, col3 = st.columns(3)

with col1:
    start_date = st.date_input(
        "Başlangıç tarihi",
        value=date(2026, 11, 27),
        format="YYYY-MM-DD"
    )

with col2:
    end_date = st.date_input(
        "Bitiş tarihi",
        value=date(2026, 12, 2),
        format="YYYY-MM-DD"
    )

with col3:
    currency = st.selectbox(
        "Para birimi",
        options=["TRY", "USD", "EUR", "GBP"],
        index=0
    )


st.caption(
    f"Seçilen filtreler: {start_date} - {end_date} | {currency}"
)

st.divider()


# --------------------------------------------------
# FİNANSAL VERİLERİ SQL SERVER'DAN GETİR
# --------------------------------------------------

if start_date > end_date:

    st.error(
        "Başlangıç tarihi bitiş tarihinden sonra olamaz."
    )

else:

    try:

        with st.spinner("SQL Server verileri yükleniyor..."):

            dataframe = get_daily_cash_summary(
                start_date=start_date,
                end_date=end_date,
                currency=currency
            )

        if dataframe.empty:

            st.warning(
                "Seçilen tarih aralığında veri bulunamadı."
            )

            st.info(
                "Tarih aralığını veya para birimini değiştirerek tekrar deneyin."
            )

            st.write("Başlangıç:", start_date)
            st.write("Bitiş:", end_date)
            st.write("Para birimi:", currency)

        else:

            # ------------------------------------------
            # FİNANSAL HESAPLAMALAR
            # ------------------------------------------

            total_inflow = sum(
                dataframe["total_inflow"],
                Decimal("0")
            )

            total_outflow = sum(
                dataframe["total_outflow"],
                Decimal("0")
            )

            net_cash_flow = sum(
                dataframe["net_cash_flow"],
                Decimal("0")
            )

            # ------------------------------------------
            # ÖZET KARTLARI
            # ------------------------------------------

            st.subheader("Nakit Akışı Özeti")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Toplam Nakit Girişi",
                format_money(total_inflow, currency)
            )

            col2.metric(
                "Toplam Nakit Çıkışı",
                format_money(total_outflow, currency)
            )

            col3.metric(
                "Net Nakit Akışı",
                format_money(net_cash_flow, currency)
            )

            st.divider()

            # ------------------------------------------
            # GRAFİKLER
            # ------------------------------------------

            st.subheader("Günlük Nakit Hareketleri")

            chart_data = dataframe.copy()

            chart_data["total_inflow"] = pd.to_numeric(
                chart_data["total_inflow"]
            )

            chart_data["total_outflow"] = pd.to_numeric(
                chart_data["total_outflow"]
            )

            chart_data["net_cash_flow"] = pd.to_numeric(
                chart_data["net_cash_flow"]
            )

            chart_data["transaction_date"] = pd.to_datetime(
                chart_data["transaction_date"]
            )

            chart_data = chart_data.set_index(
                "transaction_date"
            )

            st.bar_chart(
                chart_data[
                    ["total_inflow", "total_outflow"]
                ],
                width="stretch"
            )

            st.subheader("Net Nakit Akışı")

            st.line_chart(
                chart_data["net_cash_flow"],
                width="stretch"
            )

            st.divider()

            # ------------------------------------------
            # VERİ TABLOSU
            # ------------------------------------------

            with st.expander(
                "Günlük finansal veri detayları"
            ):

                st.dataframe(
                    dataframe,
                    width="stretch",
                    hide_index=True
                )

            # ------------------------------------------
            # VERİ KAYNAĞI BİLGİSİ
            # ------------------------------------------

            st.success(
                f"SQL Server bağlantısı başarılı. "
                f"Getirilen kayıt sayısı: {len(dataframe)}"
            )

    except ValueError as error:

        st.error(str(error))

    except Exception as error:

        logger.error(
            "Dashboard data loading failed: %s",
            type(error).__name__
        )

        st.error(
            "Finansal veriler yüklenirken bir hata oluştu. "
            "Veritabanı bağlantısını ve uygulama loglarını kontrol edin."
        )


# --------------------------------------------------
# ALT BİLGİ
# --------------------------------------------------

st.divider()

st.caption(
    "HazineAI | Treasury Intelligence Platform | "
    "SQL Server + TCMB"
)
