from abc import ABC, abstractmethod

from core.models import Carrier
from core.enums import CargoType


class BaseCarrier(ABC):
    def __init__(self, carrier: Carrier):
        self.carrier = carrier

    @abstractmethod
    def get_rate(self, weight_kg: float, distance_km: float, cargo_type: CargoType) -> float:
        pass

    @abstractmethod
    def get_transit_estimate(self, distance_km: float) -> float:
        pass

    def supports_hazmat(self) -> bool:
        return False
