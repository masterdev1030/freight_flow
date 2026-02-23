from core.models import Cargo
from core.enums import HazmatClass, TransportMode

_AIR_PROHIBITED = {HazmatClass.EXPLOSIVES, HazmatClass.RADIOACTIVE}
_OCEAN_RESTRICTED = {HazmatClass.EXPLOSIVES}
_RAIL_RESTRICTED = {HazmatClass.EXPLOSIVES, HazmatClass.RADIOACTIVE}


class HazmatRegulationChecker:
    def check_transport_mode(self, hazmat_class: HazmatClass, mode: TransportMode) -> bool:
        if mode == TransportMode.AIR:
            return hazmat_class not in _AIR_PROHIBITED
        if mode == TransportMode.OCEAN:
            return hazmat_class not in _OCEAN_RESTRICTED
        if mode == TransportMode.RAIL:
            return hazmat_class not in _RAIL_RESTRICTED
        return True

    def check_documentation(self, cargo: Cargo) -> list[str]:
        issues = []
        if cargo.hazmat_class is None:
            return issues
        if not cargo.hazmat_un_number or not cargo.hazmat_un_number.strip():
            issues.append("hazmat cargo requires un_number")
        return issues
