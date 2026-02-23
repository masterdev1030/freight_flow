from config.settings import get_settings
from ._trade_zones import get_trade_zones


def find_shared_agreements(country1: str, country2: str) -> list[str]:
    countries = get_settings().countries
    c1_blocs = countries.get(country1, {}).get("trade_blocs", [])
    c2_blocs = set(countries.get(country2, {}).get("trade_blocs", []))
    agreements = get_trade_zones().get("trade_agreements", {})
    shared = []
    for name in c1_blocs:
        if name in c2_blocs and name in agreements:
            shared.append(name)
    return shared


def best_duty_reduction(country1: str, country2: str) -> float:
    shared = find_shared_agreements(country1, country2)
    if not shared:
        return 0.0
    agreements = get_trade_zones().get("trade_agreements", {})
    best = 0.0
    for name in shared:
        reduction = agreements.get(name, {}).get("duty_reduction", 0.0)
        if reduction > best:
            best = reduction
    return best
