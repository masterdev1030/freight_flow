from core.models import Shipment
from .sanctions import SanctionsScreener
from .hazmat_rules import HazmatRegulationChecker

_screener = SanctionsScreener()
_hazmat_checker = HazmatRegulationChecker()


def validate_shipment(shipment: Shipment) -> list[str]:
    issues = []

    if not shipment.origin:
        issues.append("origin is required")
    if not shipment.destination:
        issues.append("destination is required")
    if not shipment.cargo_items:
        issues.append("cargo is required")

    screening = _screener.screen_shipment(shipment)
    if not screening.passed:
        issues.extend(screening.reasons)

    for cargo in shipment.cargo_items:
        doc_issues = _hazmat_checker.check_documentation(cargo)
        issues.extend(doc_issues)

        if cargo.hazmat_class is not None and shipment.route:
            for leg in shipment.route.legs:
                if not _hazmat_checker.check_transport_mode(cargo.hazmat_class, leg.mode):
                    issues.append(
                        f"hazmat class {cargo.hazmat_class.name} not permitted by {leg.mode.value}"
                    )

    return issues
