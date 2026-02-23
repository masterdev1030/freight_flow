from core.models import Route
from core.enums import TransportMode


class OptimizeBy:
    COST = "cost"
    TIME = "time"
    EMISSIONS = "emissions"


class RouteOptimizer:
    def __init__(self, priority: str = OptimizeBy.COST):
        self.priority = priority

    def score(self, route: Route) -> float:
        if self.priority == OptimizeBy.COST:
            return route.total_cost
        if self.priority == OptimizeBy.TIME:
            return route.total_transit_days
        if self.priority == OptimizeBy.EMISSIONS:
            return route.total_co2
        return route.total_cost

    def optimize(self, routes: list[Route]) -> list[Route]:
        return sorted(routes, key=self.score)
