# fixed rates — in production you'd hit an API for live rates
_RATES_TO_USD = {
    "USD": 1.0,
    "EUR": 1.08,
    "GBP": 1.27,
    "CNY": 0.14,
    "JPY": 0.0067,
    "KRW": 0.00075,
    "SGD": 0.74,
    "THB": 0.028,
    "INR": 0.012,
    "AED": 0.272,
    "AUD": 0.65,
    "BRL": 0.20,
    "CAD": 0.74,
    "MXN": 0.058,
    "HKD": 0.128,
    "TWD": 0.031,
    "VND": 0.000041,
    "MYR": 0.22,
    "ZAR": 0.055,
    "CLP": 0.0011,
    "EGP": 0.032,
    "RUB": 0.011,
}


def convert_currency(amount, from_currency, to_currency="USD"):
    if from_currency == to_currency:
        return amount
    from_rate = _RATES_TO_USD.get(from_currency)
    to_rate = _RATES_TO_USD.get(to_currency)
    if from_rate is None or to_rate is None:
        raise ValueError(f"Unsupported currency pair: {from_currency} -> {to_currency}")
    usd_amount = amount * from_rate
    return usd_amount / to_rate


def get_supported_currencies():
    return list(_RATES_TO_USD.keys())
