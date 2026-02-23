from dataclasses import dataclass
from typing import Optional

from core.models import Shipment
from ._trade_zones import get_trade_zones

_BLOCKED_NAMES = frozenset(
    x.upper()
    for x in [
        "sanctions list entity",
        "denied party",
        "ofac sdn",
        "entity list",
    ]
)


@dataclass
class ScreeningResult:
    passed: bool
    reasons: list[str]


def _name_matches_blocked(name: str) -> bool:
    if not name:
        return False
    upper = name.upper()
    return any(blocked in upper for blocked in _BLOCKED_NAMES)


class SanctionsScreener:
    def __init__(self):
        tz = get_trade_zones()
        self._full_embargo = set(tz.get("sanctions", {}).get("full_embargo", []))
        self._partial = set(tz.get("sanctions", {}).get("partial_restrictions", []))

    def screen_country(self, country_code: str) -> ScreeningResult:
        reasons = []
        if country_code in self._full_embargo:
            reasons.append(f"{country_code} is under full embargo")
        if country_code in self._partial:
            reasons.append(f"{country_code} has partial trade restrictions")
        return ScreeningResult(passed=len(reasons) == 0, reasons=reasons)

    def screen_shipment(self, shipment: Shipment) -> ScreeningResult:
        reasons = []
        origin_cc = shipment.origin.country if shipment.origin else None
        dest_cc = shipment.destination.country if shipment.destination else None

        for label, cc in [("origin", origin_cc), ("destination", dest_cc)]:
            if cc:
                r = self.screen_country(cc)
                if not r.passed:
                    reasons.extend([f"{label} {x}" for x in r.reasons])

        if shipment.consignee_name and _name_matches_blocked(shipment.consignee_name):
            reasons.append("consignee name matches blocked entities list")

        return ScreeningResult(passed=len(reasons) == 0, reasons=reasons)
