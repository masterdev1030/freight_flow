import uuid
from datetime import date

from core.models import Shipment
from utils.dates import format_date

from .generator import BaseDocumentGenerator


class BillOfLadingGenerator(BaseDocumentGenerator):
    template_name = "bol_template.txt"

    def generate(self, shipment: Shipment) -> str:
        template = self._load_template()
        if template:
            return template.format(**self._gather_data(shipment))
        return super().generate(shipment)

    def _gather_data(self, shipment: Shipment) -> dict:
        vessel = "TBN"
        if shipment.route and shipment.route.legs:
            leg = shipment.route.legs[0]
            if leg.carrier:
                vessel = f"{leg.carrier.name} / V{leg.carrier.scac_code[:4] or 'N/A'}"
        port_loading = str(shipment.origin) if shipment.origin else "N/A"
        port_discharge = str(shipment.destination) if shipment.destination else "N/A"
        cargo_desc = "; ".join(c.description for c in shipment.cargo_items) or "General cargo"
        container_lines = []
        for c in shipment.containers:
            num = c.container_number or "TBD"
            seal = c.seal_number or "-"
            size = c.size.value if hasattr(c.size, "value") else str(c.size)
            container_lines.append(f"  {num}  {size}  Seal: {seal}  GW: {c.total_weight():.0f} kg")
        container_details = "\n".join(container_lines) if container_lines else "N/A"
        shipped_date = shipment.estimated_departure or shipment.booking_date or date.today()
        bl_num = f"BL-{shipment.shipment_id}-{uuid.uuid4().hex[:6].upper()}"
        return {
            "shipper_name": shipment.shipper_name or "N/A",
            "consignee_name": shipment.consignee_name or "N/A",
            "bl_number": bl_num,
            "vessel": vessel,
            "port_of_loading": port_loading,
            "port_of_discharge": port_discharge,
            "cargo_description": cargo_desc,
            "container_details": container_details,
            "date_shipped": format_date(shipped_date),
        }

    def _build_header(self, shipment: Shipment) -> str:
        data = self._gather_data(shipment)
        return (
            "=" * 80 + "\n"
            "                        BILL OF LADING\n"
            "=" * 80 + "\n"
            f"B/L No: {data['bl_number']}                                    "
            f"Shipped on board: {data['date_shipped']}\n"
            "-" * 80
        )

    def _build_body(self, shipment: Shipment) -> str:
        data = self._gather_data(shipment)
        return (
            f"\nSHIPPER:\n{data['shipper_name']}\n\n"
            f"CONSIGNEE:\n{data['consignee_name']}\n\n"
            f"VESSEL / VOYAGE:  {data['vessel']}\n"
            f"PORT OF LOADING:  {data['port_of_loading']}\n"
            f"PORT OF DISCHARGE: {data['port_of_discharge']}\n\n"
            f"CARGO DESCRIPTION:\n{data['cargo_description']}\n\n"
            f"CONTAINER DETAILS:\n{data['container_details']}"
        )

    def _build_footer(self, shipment: Shipment) -> str:
        return ""
