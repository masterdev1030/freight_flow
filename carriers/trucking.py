from core.models import Carrier
from core.enums import CargoType, TransportMode
from core.constants import AVG_SPEED

from .base import BaseCarrier

KM_TO_MILE = 0.621371
FTL_RATE_PER_MILE = 2.50
FTL_THRESHOLD_KG = 9000

# LTL: $ per cwt per 100 miles (cwt = 100 lbs)
LTL_BRACKETS = [
    (500, 12),
    (1000, 10),
    (2000, 8),
    (5000, 6),
    (9000, 5),
]


class TruckCarrier(BaseCarrier):
    def __init__(self, carrier: Carrier):
        if carrier.mode != TransportMode.TRUCK:
            raise ValueError("Carrier must be truck mode")
        super().__init__(carrier)

    def get_rate(self, weight_kg: float, distance_km: float, cargo_type: CargoType) -> float:
        miles = distance_km * KM_TO_MILE
        if weight_kg >= FTL_THRESHOLD_KG:
            return miles * FTL_RATE_PER_MILE
        rate_per_cwt = next(r for max_kg, r in LTL_BRACKETS if weight_kg <= max_kg)
        cwt = (weight_kg * 2.20462) / 100
        return (miles / 100) * cwt * rate_per_cwt

    def get_transit_estimate(self, distance_km: float) -> float:
        speed = AVG_SPEED["truck"]
        hours = distance_km / speed
        return round(hours / 24, 1)

    def supports_hazmat(self) -> bool:
        return True
