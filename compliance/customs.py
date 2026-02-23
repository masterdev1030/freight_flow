from config.settings import get_settings
from .trade_agreements import best_duty_reduction


def _lookup_hs_rate(hs_code: str) -> float:
    hs_codes = get_settings().hs_codes
    if hs_code in hs_codes:
        return hs_codes[hs_code].get("duty_rate_us", 0.0)
    chapter = hs_code.split(".")[0] if "." in hs_code else hs_code[:2]
    if chapter in hs_codes:
        return hs_codes[chapter].get("duty_rate_us", 0.0)
    return 0.0


def calculate_duty(
    hs_code: str, cargo_value_usd: float, dest_country: str, origin_country: str | None = None
) -> float:
    base_rate = _lookup_hs_rate(hs_code)
    if base_rate == 0:
        return 0.0
    base_duty = cargo_value_usd * base_rate
    reduction = best_duty_reduction(origin_country, dest_country) if origin_country else 0.0
    effective_duty = base_duty * (1 - reduction)
    return round(effective_duty, 2)
