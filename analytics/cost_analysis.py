from typing import TypedDict

from core.models import Shipment
from core.constants import DEFAULT_INSURANCE_RATE, DEFAULT_CUSTOMS_PROCESSING_FEE
from compliance.customs import calculate_duty


class CostBreakdown(TypedDict):
    freight_charges: float
    customs_duties: float
    insurance: float
    customs_processing_fee: float
    documentation_fees: float
    total: float


DOCUMENTATION_FEE = 50.0


class LandedCostCalculator:
    def __init__(self, insurance_rate: float = DEFAULT_INSURANCE_RATE):
        self.insurance_rate = insurance_rate

    def calculate(self, shipment: Shipment) -> CostBreakdown:
        freight = shipment.route.total_cost if shipment.route else 0.0
        duties = self._total_duties(shipment)
        insurance = shipment.total_value * self.insurance_rate
        customs_fee = DEFAULT_CUSTOMS_PROCESSING_FEE
        docs = DOCUMENTATION_FEE

        total = freight + duties + insurance + customs_fee + docs
        return CostBreakdown(
            freight_charges=freight,
            customs_duties=duties,
            insurance=insurance,
            customs_processing_fee=customs_fee,
            documentation_fees=docs,
            total=total,
        )

    def _total_duties(self, shipment: Shipment) -> float:
        origin = shipment.origin.country if shipment.origin else ""
        dest = shipment.destination.country if shipment.destination else ""
        total = 0.0
        for c in shipment.cargo_items:
            hs = c.hs_code or "0000.00"
            total += calculate_duty(hs, c.value_usd, dest, origin)
        return total
