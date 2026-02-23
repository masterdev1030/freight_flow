from config.settings import get_settings
from core.models import Route, RouteLeg
from core.enums import TransportMode


_DEFAULT_SUBTYPE = {
    TransportMode.OCEAN: "container",
    TransportMode.AIR: "freighter",
    TransportMode.TRUCK: "ftl",
    TransportMode.RAIL: "intermodal",
}


class EmissionCalculator:
    def __init__(self):
        self.factors = get_settings().emission_factors

    def calculate(self, route: Route, weight_tons: float) -> dict:
        leg_emissions = []
        for leg in route.legs:
            kg_co2 = self._leg_emission(leg, weight_tons)
            leg_emissions.append({"leg": leg, "co2_kg": kg_co2})
        total = sum(e["co2_kg"] for e in leg_emissions)
        return {"legs": leg_emissions, "total_kg": total}

    def _leg_emission(self, leg: RouteLeg, weight_tons: float) -> float:
        mode_key = leg.mode.value
        if mode_key not in self.factors:
            return 0.0
        subtypes = self.factors[mode_key]
        sub = _DEFAULT_SUBTYPE.get(leg.mode, list(subtypes.keys())[0])
        if sub not in subtypes:
            sub = list(subtypes.keys())[0]
        g_per_ton_km = subtypes[sub]
        grams = leg.distance_km * weight_tons * g_per_ton_km
        return grams / 1000

    def compare_routes(self, routes: list[Route], weight_tons: float) -> list[tuple[Route, float]]:
        results = [(r, self.calculate(r, weight_tons)["total_kg"]) for r in routes]
        return sorted(results, key=lambda x: x[1])
