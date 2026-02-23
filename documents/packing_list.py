from core.models import Shipment
from utils.formatters import fmt_weight

from .generator import BaseDocumentGenerator


class PackingListGenerator(BaseDocumentGenerator):
    template_name = "packing_template.txt"

    def generate(self, shipment: Shipment) -> str:
        template = self._load_template()
        if template:
            return template.format(**self._gather_data(shipment))
        return super().generate(shipment)

    def _gather_data(self, shipment: Shipment) -> dict:
        total_pkgs = sum(c.quantity for c in shipment.cargo_items)
        gross = shipment.total_weight
        net = gross
        sections = []
        for cnt in shipment.containers:
            num = cnt.container_number or "TBD"
            items = []
            for c in cnt.cargo_items:
                dims = f"{c.length_cm}x{c.width_cm}x{c.height_cm} cm" if c.length_cm else "N/A"
                items.append(
                    f"    - {c.description}: {c.quantity} pkg, "
                    f"GW: {fmt_weight(c.total_weight_kg)}, NW: {fmt_weight(c.weight_kg * c.quantity)}, "
                    f"Dims: {dims}"
                )
            item_lines = "\n".join(items) if items else "    (no items)"
            cnt_gross = cnt.total_weight()
            sections.append(
                f"Container {num}:\n{item_lines}\n  Container GW: {fmt_weight(cnt_gross)}"
            )
        if not sections:
            for c in shipment.cargo_items:
                dims = f"{c.length_cm}x{c.width_cm}x{c.height_cm} cm" if c.length_cm else "N/A"
                sections.append(
                    f"  - {c.description}: {c.quantity} pkg, "
                    f"GW: {fmt_weight(c.total_weight_kg)}, Dims: {dims}"
                )
        container_sections = "\n\n".join(sections) if sections else "N/A"
        return {
            "shipment_id": shipment.shipment_id,
            "total_packages": total_pkgs,
            "container_sections": container_sections,
            "gross_weight": fmt_weight(gross),
            "net_weight": fmt_weight(net),
        }

    def _build_header(self, shipment: Shipment) -> str:
        data = self._gather_data(shipment)
        return (
            "=" * 80 + "\n"
            "                        PACKING LIST\n"
            "=" * 80 + "\n"
            f"Shipment: {data['shipment_id']}                              "
            f"Total packages: {data['total_packages']}\n"
            "-" * 80
        )

    def _build_body(self, shipment: Shipment) -> str:
        data = self._gather_data(shipment)
        return (
            f"\n{data['container_sections']}\n\n"
            f"-" * 80 + "\n"
            f"TOTALS:\n"
            f"  Gross weight:  {data['gross_weight']}\n"
            f"  Net weight:    {data['net_weight']}"
        )

    def _build_footer(self, shipment: Shipment) -> str:
        return ""
