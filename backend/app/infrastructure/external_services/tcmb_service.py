from decimal import Decimal
from urllib.request import urlopen
from xml.etree import ElementTree

from backend.app.core.config import settings


def get_tcmb_rates() -> dict[str, dict[str, Decimal]]:
    """TCMB günlük gösterge kurlarını döndürür."""
    with urlopen(settings.TCMB_RATES_URL, timeout=15) as response:
        xml_content = response.read()

    root = ElementTree.fromstring(xml_content)
    rates = {}

    for currency_code in ("USD", "EUR"):
        node = root.find(f"./Currency[@CurrencyCode='{currency_code}']")
        if node is None:
            continue

        buying = node.findtext("ForexBuying")
        selling = node.findtext("ForexSelling")

        rates[currency_code] = {
            "forex_buying": Decimal(buying) if buying else Decimal("0"),
            "forex_selling": Decimal(selling) if selling else Decimal("0"),
        }

    return rates
