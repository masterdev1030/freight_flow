from datetime import date, timedelta

from core.models import Shipment
from utils.dates import estimate_arrival_date


class ETACalculator:
    def __init__(self, shipment: Shipment):
        self.shipment = shipment

    def calculate_eta(self, departure_date: date) -> date | None:
        route = self.shipment.route
        if not route or not route.legs:
            return None
        total_days = sum(leg.transit_days for leg in route.legs)
        return estimate_arrival_date(departure_date, total_days)

    def recalculate_eta(
        self,
        departure_date: date,
        current_leg_index: int,
        delay_days: float,
    ) -> date | None:
        route = self.shipment.route
        if not route or not route.legs:
            return None
        total_days = 0.0
        for i, leg in enumerate(route.legs):
            total_days += leg.transit_days
            if i == current_leg_index:
                total_days += delay_days
        return estimate_arrival_date(departure_date, total_days)
