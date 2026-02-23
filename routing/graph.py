import yaml
from pathlib import Path

from core.enums import TransportMode
from core.exceptions import RoutingError

from config.settings import get_settings

MODE_MAP = {
    "ocean": TransportMode.OCEAN,
    "rail": TransportMode.RAIL,
    "truck": TransportMode.TRUCK,
}


def _load_hub_connections() -> dict:
    settings = get_settings()
    path = settings.config_dir / "ports.yaml"
    if not path.exists():
        raise RoutingError(f"ports.yaml not found at {path}")
    with open(path) as f:
        data = yaml.safe_load(f)
    return data.get("hub_connections", {})


def build_graph() -> dict[str, list[tuple[str, TransportMode]]]:
    connections = _load_hub_connections()
    graph = {}
    all_ports = set(connections.keys())
    for port_code, modes in connections.items():
        for mode_str, dest_codes in modes.items():
            all_ports.update(dest_codes)
    for p in all_ports:
        graph[p] = []
    for port_code, modes in connections.items():
        for mode_str, dest_codes in modes.items():
            mode = MODE_MAP.get(mode_str)
            if mode is None:
                continue
            for dest in dest_codes:
                graph[port_code].append((dest, mode))
    return graph


def find_paths(origin: str, dest: str, graph: dict, max_hops: int = 5) -> list[list[tuple[str, str, TransportMode]]]:
    if origin not in graph or dest not in graph:
        return []
    paths = []
    queue = [(origin, [], {origin})]

    while queue:
        node, legs, visited = queue.pop(0)
        if node == dest and legs:
            paths.append(legs)
            continue
        if len(legs) >= max_hops:
            continue
        for neighbor, mode in graph.get(node, []):
            if neighbor in visited:
                continue
            new_legs = legs + [(node, neighbor, mode)]
            queue.append((neighbor, new_legs, visited | {neighbor}))

    return paths
