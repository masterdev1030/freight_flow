from typing import Union

from core.models import Cargo, Container
from core.enums import TransportMode
from core.constants import VOLUMETRIC_DIVISOR, CONTAINER_SPECS


def calculate_chargeable_weight(cargo: Cargo, mode: Union[TransportMode, str]) -> float:
    actual = cargo.total_weight_kg
    vol = volumetric_weight(cargo, mode)
    return max(actual, vol)


def volumetric_weight(cargo: Cargo, mode: Union[TransportMode, str]) -> float:
    key = mode.value if hasattr(mode, "value") else mode
    divisor = VOLUMETRIC_DIVISOR.get(key, 6000)
    vol_cm3 = cargo.length_cm * cargo.width_cm * cargo.height_cm * cargo.quantity
    return vol_cm3 / divisor if divisor > 0 else 0.0


def gross_weight(containers: list[Container]) -> float:
    total = 0.0
    for c in containers:
        tare = CONTAINER_SPECS[c.size]["tare_weight_kg"]
        total += tare + c.total_weight()
    return total
