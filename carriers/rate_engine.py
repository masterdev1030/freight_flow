import yaml
from pathlib import Path

from core.models import Carrier
from core.enums import TransportMode, CargoType
from config.settings import get_settings

from .base import BaseCarrier
from .trucking import TruckCarrier
from .rail import RailCarrier
from .ocean import OceanCarrier
from .air import AirCarrier

CARRIER_CLASSES = {
    TransportMode.TRUCK: TruckCarrier,
    TransportMode.RAIL: RailCarrier,
    TransportMode.OCEAN: OceanCarrier,
    TransportMode.AIR: AirCarrier,
}


class RateEngine:
    def __init__(self):
        self._carriers: dict[TransportMode, list[BaseCarrier]] = {}
        self._load_carriers()

    def _load_carriers(self):
        carrier_path = get_settings().config_dir / "carriers.yaml"
        with open(carrier_path) as f:
            data = yaml.safe_load(f)

        for mode_str, entries in data.items():
            try:
                mode = TransportMode(mode_str)
            except ValueError:
                continue
            cls = CARRIER_CLASSES.get(mode)
            if not cls:
                continue
            carriers = []
            for e in entries:
                carrier = Carrier(
                    id=e["id"],
                    name=e["name"],
                    mode=mode,
                    scac_code=e.get("scac", ""),
                    reliability_score=e.get("reliability", 0.8),
                )
                carriers.append(cls(carrier))
            self._carriers[mode] = carriers

    def get_best_rate(
        self,
        mode: TransportMode,
        weight_kg: float,
        distance_km: float,
        cargo_type: CargoType = CargoType.GENERAL,
    ) -> tuple[BaseCarrier, float]:
        carriers = self._carriers.get(mode, [])
        if not carriers:
            raise ValueError(f"No carriers configured for {mode.value}")

        best = None
        best_rate = float("inf")
        for c in carriers:
            rate = c.get_rate(weight_kg, distance_km, cargo_type)
            if rate < best_rate:
                best_rate = rate
                best = c
        return best, best_rate
