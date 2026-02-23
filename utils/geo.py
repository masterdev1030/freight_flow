import math

from core.constants import EARTH_RADIUS_KM


def haversine(lat1, lon1, lat2, lon2):
    """Great-circle distance between two points on Earth."""
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return EARTH_RADIUS_KM * 2 * math.asin(math.sqrt(a))


def bearing(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlon = lon2 - lon1
    x = math.sin(dlon) * math.cos(lat2)
    y = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dlon)
    initial_bearing = math.atan2(x, y)
    return (math.degrees(initial_bearing) + 360) % 360


def midpoint(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlon = lon2 - lon1
    bx = math.cos(lat2) * math.cos(dlon)
    by = math.cos(lat2) * math.sin(dlon)
    lat3 = math.atan2(
        math.sin(lat1) + math.sin(lat2),
        math.sqrt((math.cos(lat1) + bx) ** 2 + by ** 2)
    )
    lon3 = lon1 + math.atan2(by, math.cos(lat1) + bx)
    return math.degrees(lat3), math.degrees(lon3)


def ocean_distance_factor(straight_line_km):
    """Rough multiplier for actual shipping routes vs straight line.
    Ocean routes are ~20-40% longer than great circle due to landmasses, canals, etc."""
    if straight_line_km < 2000:
        return straight_line_km * 1.15
    elif straight_line_km < 8000:
        return straight_line_km * 1.25
    else:
        return straight_line_km * 1.35


def road_distance_factor(straight_line_km):
    """Roads are typically 1.2-1.4x the straight line distance."""
    return straight_line_km * 1.3
