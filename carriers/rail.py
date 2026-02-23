from core.models import Carrier
from core.enums import CargoType, TransportMode
from core.constants import AVG_SPEED

from .base import BaseCarrier

KM_TO_MILE = 0.621371
RATE_PER_TEU_MILE = 1.85


class RailCarrier(BaseCarrier):
    def __init__(self, carrier: Carrier):
        if carrier.mode != TransportMode.RAIL:
            raise ValueError("Carrier must be rail mode")
        super().__init__(carrier)

    def get_rate(self, weight_kg: float, distance_km: float, cargo_type: CargoType) -> float:
        miles = distance_km * KM_TO_MILE
        teus = max(1, weight_kg / 18000)
        return miles * teus * RATE_PER_TEU_MILE

    def get_transit_estimate(self, distance_km: float) -> float:
        speed = AVG_SPEED["rail"]
        hours = distance_km / speed
        return round(hours / 24, 1)

    def supports_hazmat(self) -> bool:
        return True
