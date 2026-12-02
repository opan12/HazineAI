
import logging
from datetime import date
from typing import Optional

import pandas as pd
from sqlalchemy import text

from database.database import engine


# --------------------------------------------------
# Logging Configuration
# --------------------------------------------------

logger = logging.getLogger("hazineai.database.read_data")


# --------------------------------------------------
# Data Access Configuration
# --------------------------------------------------

MAX_DATE_RANGE_DAYS = 366

ALLOWED_CURRENCIES = {
    "TRY",
    "USD",
    "EUR",
    "GBP",
}


# --------------------------------------------------
# Input Validation
# --------------------------------------------------

def validate_date_range(
    start_date: date,
    end_date: date
) -> None:

    if not isinstance(start_date, date):
        raise ValueError("Başlangıç tarihi geçersiz.")

    if not isinstance(end_date, date):
        raise ValueError("Bitiş tarihi geçersiz.")

    if start_date > end_date:
        raise ValueError("Başlangıç tarihi bitiş tarihinden sonra olamaz.")

    date_range = (end_date - start_date).days

    if date_range > MAX_DATE_RANGE_DAYS:
        raise ValueError("İzin verilen tarih aralığı 366 günü aşamaz.")


def validate_currency(currency: Optional[str]) -> None:

    if currency is not None:
        if currency not in ALLOWED_CURRENCIES:
            raise ValueError("Desteklenmeyen para birimi.")


# --------------------------------------------------
# Daily Cash Flow Data Access
# --------------------------------------------------

def get_daily_cash_summary(
    start_date: date,
    end_date: date,
    currency: Optional[str] = "TRY"
) -> pd.DataFrame:

    """
    Günlük nakit giriş ve çıkış özetini getirir.

    Hassas işlem açıklamaları veya kaynak bilgileri
    sorguya dahil edilmez.
    """

    validate_date_range(start_date, end_date)
    validate_currency(currency)

    query = text("""
        SELECT
            transaction_date,
            currency,

            SUM(
                CASE
                    WHEN direction = 'IN'
                    THEN amount
                    ELSE 0
                END
            ) AS total_inflow,

            SUM(
                CASE
                    WHEN direction = 'OUT'
                    THEN amount
                    ELSE 0
                END
            ) AS total_outflow,

            SUM(
                CASE
                    WHEN direction = 'IN'
                    THEN amount
                    WHEN direction = 'OUT'
                    THEN -amount
                    ELSE 0
                END
            ) AS net_cash_flow

        FROM dbo.cash_transactions

        WHERE transaction_date >= :start_date
          AND transaction_date < DATEADD(
              DAY, 1, :end_date
          )
          AND (
              :currency IS NULL
              OR currency = :currency
          )

        GROUP BY
            transaction_date,
            currency

        ORDER BY
            transaction_date,
            currency;
    """)

    parameters = {
        "start_date": start_date,
        "end_date": end_date,
        "currency": currency,
    }

    try:
        with engine.connect() as connection:

            dataframe = pd.read_sql_query(
                query,
                connection,
                params=parameters
            )

        logger.info(
            "Daily cash summary retrieved. "
            "Date range: %s - %s, Record count: %s",
            start_date,
            end_date,
            len(dataframe)
        )

        return dataframe

    except Exception as error:

        # Finansal kayıtlar ve sorgu parametreleri loglanmaz.
        logger.error(
            "Daily cash summary retrieval failed. Error type: %s",
            type(error).__name__
        )

        raise RuntimeError(
            "Finansal veriler alınırken bir hata oluştu."
        ) from None


# --------------------------------------------------
# Application Entry Point
# --------------------------------------------------

def main():

    start_date = date(2026, 11, 27)
    end_date = date(2026, 12, 2)

    print("HazineAI - Financial Data Access")
    print("--------------------------------")

    dataframe = get_daily_cash_summary(
        start_date=start_date,
        end_date=end_date,
        currency="TRY"
    )

    print("Veri erişimi başarılı.")
    print(f"Getirilen kayıt sayısı: {len(dataframe)}")
    print(f"Sütunlar: {list(dataframe.columns)}")


if __name__ == "__main__":
    main()
