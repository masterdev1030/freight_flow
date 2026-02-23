from pathlib import Path

from core.models import Shipment
from core.exceptions import DocumentError


class BaseDocumentGenerator:
    template_name: str | None = None

    def generate(self, shipment: Shipment) -> str:
        return self.render(
            self._build_header(shipment),
            self._build_body(shipment),
            self._build_footer(shipment),
        )

    def render(self, header: str, body: str, footer: str) -> str:
        parts = [p for p in (header, body, footer) if p]
        return "\n\n".join(parts)

    def _build_header(self, shipment: Shipment) -> str:
        return ""

    def _build_body(self, shipment: Shipment) -> str:
        return ""

    def _build_footer(self, shipment: Shipment) -> str:
        return ""

    def _load_template(self) -> str | None:
        if not self.template_name:
            return None
        try:
            base = Path(__file__).parent / "templates"
            path = base / self.template_name
            return path.read_text(encoding="utf-8")
        except (OSError, IOError):
            return None
