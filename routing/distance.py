from core.enums import TransportMode
from utils.geo import haversine, ocean_distance_factor, road_distance_factor


def distance_km(lat1: float, lon1: float, lat2: float, lon2: float, mode: TransportMode) -> float:
    straight = haversine(lat1, lon1, lat2, lon2)
    if mode == TransportMode.OCEAN:
        return ocean_distance_factor(straight)
    if mode in (TransportMode.TRUCK, TransportMode.RAIL):
        return road_distance_factor(straight)
    return straight
