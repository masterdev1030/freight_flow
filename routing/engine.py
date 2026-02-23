from core.models import Port, RouteLeg, Route
from core.exceptions import RoutingError

from config.settings import get_settings

from .graph import build_graph, find_paths
from .distance import distance_km
from .transit_time import transit_days


def _port_from_code(code: str, ports_data: dict) -> Port:
    data = ports_data.get(code)
    if not data:
        raise RoutingError(f"Unknown port: {code}")
    return Port(
        code=code,
        name=data["name"],
        country=data["country"],
        lat=data["lat"],
        lon=data["lon"],
        is_airport=code in get_settings().airports,
        timezone=data.get("timezone", "UTC"),
    )


class RoutingEngine:
    def __init__(self):
        self._graph = None
        self._ports_data = None

    def _ensure_loaded(self):
        if self._graph is None:
            self._graph = build_graph()
        if self._ports_data is None:
            self._ports_data = get_settings().ports

    def find_routes(self, origin_code: str, dest_code: str,
                    max_hops: int = 5, allowed_modes=None) -> list[Route]:
        self._ensure_loaded()
        leg_seqs = find_paths(origin_code, dest_code, self._graph, max_hops)
        routes = []
        for seq in leg_seqs:
            legs = []
            skip = False
            for from_code, to_code, mode in seq:
                if allowed_modes and mode not in allowed_modes:
                    skip = True
                    break
                from_port = _port_from_code(from_code, self._ports_data)
                to_port = _port_from_code(to_code, self._ports_data)
                dist = distance_km(from_port.lat, from_port.lon, to_port.lat, to_port.lon, mode)
                days = transit_days(dist, mode)
                leg = RouteLeg(
                    origin=from_port,
                    destination=to_port,
                    mode=mode,
                    distance_km=round(dist, 1),
                    transit_days=days,
                )
                legs.append(leg)
            if not skip and legs:
                routes.append(Route(legs=legs))
        return routes
