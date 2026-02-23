from core.models import Carrier
from core.enums import CargoType, TransportMode
from core.constants import AVG_SPEED

from .base import BaseCarrier

RATE_PER_KG = 3.25
MIN_CHARGE = 85


class AirCarrier(BaseCarrier):
    def __init__(self, carrier: Carrier):
        if carrier.mode != TransportMode.AIR:
            raise ValueError("Carrier must be air mode")
        super().__init__(carrier)

    def get_rate(self, weight_kg: float, distance_km: float, cargo_type: CargoType) -> float:
        chargeable = max(weight_kg, 1)
        rate = chargeable * RATE_PER_KG
        return max(rate, MIN_CHARGE)

    def get_transit_estimate(self, distance_km: float) -> float:
        speed = AVG_SPEED["air"]
        hours = distance_km / speed
        return round(hours / 24, 1)

    def supports_hazmat(self) -> bool:
        return False
