from typing import Optional

from core.enums import CargoType
from config.settings import get_settings

_KEYWORDS = {
    CargoType.REFRIGERATED: ["frozen", "chilled", "refrigerated", "perishable", "cold chain"],
    CargoType.HAZMAT: ["battery", "lithium", "hazmat", "dangerous", "flammable", "toxic", "corrosive", "explosive", "radioactive"],
    CargoType.BULK: ["grain", "coal", "ore", "sand", "cement", "bulk"],
    CargoType.LIQUID: ["oil", "chemical", "liquid", "fuel", "petrol"],
    CargoType.OVERSIZED: ["machinery", "equipment", "oversized", "heavy lift", "project cargo"],
    CargoType.LIVESTOCK: ["livestock", "cattle", "horses", "animals", "live animals"],
}


def lookup_hs_code(code: str) -> Optional[tuple[str, float]]:
    """Returns (description, duty_rate_us) or None if not found."""
    settings = get_settings()
    entry = settings.hs_codes.get(str(code).strip())
    if entry is None:
        return None
    return entry["desc"], entry["duty_rate_us"]


def classify_cargo(description_text: str) -> CargoType:
    text = description_text.lower()
    for cargo_type, keywords in _KEYWORDS.items():
        if any(kw in text for kw in keywords):
            return cargo_type
    return CargoType.GENERAL
