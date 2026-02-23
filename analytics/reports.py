from core.models import Shipment, Route
from utils.formatters import (
    fmt_currency,
    fmt_weight,
    fmt_co2,
    fmt_distance,
    fmt_table,
    fmt_days,
)
from .cost_analysis import LandedCostCalculator
from .carbon import EmissionCalculator


class ReportGenerator:
    def __init__(self):
        self.cost_calc = LandedCostCalculator()
        self.emission_calc = EmissionCalculator()

    def generate_shipment_summary(self, shipment: Shipment) -> str:
        lines = []
        lines.append(f"Shipment: {shipment.shipment_id}")
        lines.append(f"Status: {shipment.status.value}")
        lines.append(f"Origin: {shipment.origin}")
        lines.append(f"Destination: {shipment.destination}")
        lines.append(f"Weight: {fmt_weight(shipment.total_weight)}")
        lines.append(f"Value: {fmt_currency(shipment.total_value)}")
        lines.append("")

        if shipment.route:
            lines.append("Route:")
            for i, leg in enumerate(shipment.route.legs, 1):
                lines.append(
                    f"  {i}. {leg.origin} -> {leg.destination} "
                    f"({leg.mode.value}) {fmt_distance(leg.distance_km)} "
                    f"{fmt_days(leg.transit_days)}"
                )
            lines.append(f"  Total: {fmt_distance(shipment.route.total_distance)} "
                        f"{fmt_days(shipment.route.total_transit_days)}")
            lines.append("")

        breakdown = self.cost_calc.calculate(shipment)
        lines.append("Cost breakdown:")
        lines.append(f"  Freight: {fmt_currency(breakdown['freight_charges'])}")
        lines.append(f"  Customs duties: {fmt_currency(breakdown['customs_duties'])}")
        lines.append(f"  Insurance: {fmt_currency(breakdown['insurance'])}")
        lines.append(f"  Customs processing: {fmt_currency(breakdown['customs_processing_fee'])}")
        lines.append(f"  Documentation: {fmt_currency(breakdown['documentation_fees'])}")
        lines.append(f"  Total: {fmt_currency(breakdown['total'])}")
        lines.append("")

        if shipment.route:
            emissions = self.emission_calc.calculate(
                shipment.route, shipment.total_weight / 1000
            )
            lines.append(f"Emissions: {fmt_co2(emissions['total_kg'])}")
            lines.append("")

        lines.append(f"Compliance: {'Hazmat' if shipment.has_hazmat else 'General'} cargo")
        return "\n".join(lines)

    def generate_route_comparison(
        self,
        routes: list[Route],
        cargo_weight: float,
    ) -> str:
        weight_tons = cargo_weight / 1000
        rows = []
        for r in routes:
            emissions = self.emission_calc.calculate(r, weight_tons)
            rows.append([
                fmt_distance(r.total_distance),
                fmt_days(r.total_transit_days),
                fmt_currency(r.total_cost),
                fmt_co2(emissions["total_kg"]),
            ])
        headers = ["Distance", "Transit", "Cost", "CO2"]
        return fmt_table(headers, rows)
