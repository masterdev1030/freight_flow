from datetime import date

from core.models import Shipment
from utils.formatters import fmt_currency
from utils.dates import format_date

from .generator import BaseDocumentGenerator


class CommercialInvoiceGenerator(BaseDocumentGenerator):
    template_name = "invoice_template.txt"

    def generate(self, shipment: Shipment) -> str:
        template = self._load_template()
        if template:
            return template.format(**self._gather_data(shipment))
        return super().generate(shipment)

    def _gather_data(self, shipment: Shipment) -> dict:
        inv_num = f"INV-{shipment.shipment_id}"
        inv_date = format_date(shipment.booking_date or date.today())
        seller = shipment.shipper_name or "N/A"
        buyer = shipment.consignee_name or "N/A"
        origin_country = shipment.origin.country if shipment.origin else "N/A"
        buyer_country = shipment.destination.country if shipment.destination else "N/A"
        lines = []
        for i, c in enumerate(shipment.cargo_items, 1):
            qty = c.quantity
            unit_price = c.value_usd / qty if qty else 0
            amt = c.value_usd
            hs = c.hs_code or "N/A"
            lines.append(
                f"  {i}. {c.description}  HS:{hs}  Qty:{qty}  "
                f"@ {fmt_currency(unit_price)}  = {fmt_currency(amt)}"
            )
        line_items = "\n".join(lines) if lines else "N/A"
        total = shipment.total_value
        incoterm = shipment.incoterm.value if hasattr(shipment.incoterm, "value") else str(shipment.incoterm)
        return {
            "invoice_number": inv_num,
            "invoice_date": inv_date,
            "seller_name": seller,
            "buyer_name": buyer,
            "country_of_origin": origin_country,
            "buyer_country": buyer_country,
            "line_items": line_items,
            "subtotal": fmt_currency(total),
            "total": fmt_currency(total),
            "incoterm": incoterm,
        }

    def _build_header(self, shipment: Shipment) -> str:
        data = self._gather_data(shipment)
        return (
            "=" * 80 + "\n"
            "                     COMMERCIAL INVOICE\n"
            "=" * 80 + "\n"
            f"Invoice No: {data['invoice_number']}                              "
            f"Date: {data['invoice_date']}\n"
            "-" * 80
        )

    def _build_body(self, shipment: Shipment) -> str:
        data = self._gather_data(shipment)
        return (
            f"\nSELLER:                                    BUYER:\n"
            f"{data['seller_name']}                               {data['buyer_name']}\n"
            f"{data['country_of_origin']}                         {data['buyer_country']}\n"
            f"-" * 80 + "\n\n"
            f"LINE ITEMS:\n{data['line_items']}\n\n"
            f"-" * 80 + "\n"
            f"SUBTOTAL:     {data['subtotal']}\n"
            f"Incoterm:     {data['incoterm']}\n"
            f"TOTAL:        {data['total']}"
        )

    def _build_footer(self, shipment: Shipment) -> str:
        return ""
