from core.constants import AVG_SPEED
from core.enums import TransportMode

PORT_DWELL_DAYS = 1.0


def transit_days(distance_km: float, mode: TransportMode, include_dwell: bool = True) -> float:
    speed = AVG_SPEED.get(mode.value, 50.0)
    hours = distance_km / speed
    days = hours / 24.0
    if include_dwell:
        days += PORT_DWELL_DAYS
    return round(days, 2)
