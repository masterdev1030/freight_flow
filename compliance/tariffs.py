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


class TariffSchedule:
    def get_rate(
        self, hs_code: str, origin_country: str, dest_country: str
    ) -> float:
        base = _lookup_hs_rate(hs_code)
        if base == 0:
            return 0.0
        reduction = best_duty_reduction(origin_country, dest_country)
        return round(base * (1 - reduction), 4)
