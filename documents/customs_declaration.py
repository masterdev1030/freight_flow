from core.models import Shipment
from utils.formatters import fmt_currency

from compliance.customs import calculate_duty

from .generator import BaseDocumentGenerator


_SEP = "=" * 80
_DASH = "-" * 80


class CustomsDeclarationGenerator(BaseDocumentGenerator):
    def _build_header(self, shipment: Shipment) -> str:
        return (
            f"{_SEP}\n"
            "                   CUSTOMS DECLARATION\n"
            f"{_SEP}\n"
            f"Importer: {shipment.consignee_name or 'N/A'}\n"
            f"Exporter: {shipment.shipper_name or 'N/A'}\n"
            f"{_DASH}"
        )

    def _build_body(self, shipment: Shipment) -> str:
        origin = shipment.origin.country if shipment.origin else ""
        dest = shipment.destination.country if shipment.destination else ""
        lines = []
        total_duty = 0.0
        for c in shipment.cargo_items:
            hs = c.hs_code or "0000.00"
            duty = calculate_duty(hs, c.value_usd, dest, origin)
            total_duty += duty
            lines.append(
                f"  HS {hs}  {c.description}  Value: {fmt_currency(c.value_usd)}  "
                f"Duty: {fmt_currency(duty)}  Origin: {origin or 'N/A'}"
            )
        body = "\n".join(lines) if lines else "N/A"
        return (
            f"\n{body}\n\n"
            f"{_DASH}\n"
            f"Total declared value: {fmt_currency(shipment.total_value)}\n"
            f"Total duty: {fmt_currency(total_duty)}\n"
            f"Country of origin: {origin or 'N/A'}"
        )

    def _build_footer(self, shipment: Shipment) -> str:
        return ""
