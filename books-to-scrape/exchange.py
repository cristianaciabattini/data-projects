"""Get today's pound → euro exchange rate from the Frankfurter API (European Central Bank data, no key needed)."""

import requests

RATE_URL = "https://api.frankfurter.dev/v1/latest?base=GBP&symbols=EUR"


def get_gbp_to_eur():
    """Return (rate, date), e.g. (1.195, "2026-12-15"), or None if the API does not answer."""
    try:
        response = requests.get(RATE_URL, timeout=5)
        response.raise_for_status()
        data = response.json()                       # {"base": "GBP", "date": "...", "rates": {"EUR": 1.195}}
        return float(data["rates"]["EUR"]), data["date"]
    except (requests.RequestException, KeyError, ValueError):
        return None                                  # no rate: the app keeps working in pounds
