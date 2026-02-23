from core.models import Carrier
from core.enums import CargoType, ContainerSize, TransportMode
from core.constants import AVG_SPEED, CONTAINER_SPECS

from .base import BaseCarrier

# base rate per TEU (20ft), FEU is ~1.6x
RATE_20FT = 1850
RATE_40FT = 2950
BAF = 185
THC = 125
DOC_FEE = 45


class OceanCarrier(BaseCarrier):
    def __init__(self, carrier: Carrier):
        if carrier.mode != TransportMode.OCEAN:
            raise ValueError("Carrier must be ocean mode")
        super().__init__(carrier)

    def get_rate(self, weight_kg: float, distance_km: float, cargo_type: CargoType) -> float:
        if weight_kg <= CONTAINER_SPECS[ContainerSize.TEU_20]["max_payload_kg"]:
            base = RATE_20FT
        else:
            base = RATE_40FT
        return base + BAF + THC + DOC_FEE

    def get_transit_estimate(self, distance_km: float) -> float:
        speed = AVG_SPEED["ocean"]
        hours = distance_km / speed
        return round(hours / 24, 1)

    def supports_hazmat(self) -> bool:
        return True
