from core.models import Cargo, Container
from core.enums import HazmatClass, TransportMode

_AIR_RESTRICTED = {HazmatClass.EXPLOSIVES, HazmatClass.RADIOACTIVE}

_INCOMPATIBLE_PAIRS = frozenset([
    (HazmatClass.EXPLOSIVES, HazmatClass.FLAMMABLE_LIQUIDS),
    (HazmatClass.EXPLOSIVES, HazmatClass.FLAMMABLE_SOLIDS),
    (HazmatClass.EXPLOSIVES, HazmatClass.OXIDIZERS),
    (HazmatClass.FLAMMABLE_LIQUIDS, HazmatClass.OXIDIZERS),
    (HazmatClass.FLAMMABLE_SOLIDS, HazmatClass.OXIDIZERS),
])


class HazmatValidator:
    def validate_mode(self, cargo: Cargo, mode: TransportMode) -> list[str]:
        violations = []
        if cargo.hazmat_class is None:
            return violations
        if mode == TransportMode.AIR and cargo.hazmat_class in _AIR_RESTRICTED:
            violations.append(f"Hazmat class {cargo.hazmat_class.name} not permitted by air")
        return violations

    def validate_container(self, container: Container) -> list[str]:
        violations = []
        hazmat_items = [c for c in container.cargo_items if c.hazmat_class is not None]
        if len(hazmat_items) < 2:
            return violations

        classes = [c.hazmat_class for c in hazmat_items]
        for i, a in enumerate(classes):
            for b in classes[i + 1:]:
                pair = (a, b) if a.value < b.value else (b, a)
                if pair in _INCOMPATIBLE_PAIRS:
                    violations.append(f"Incompatible hazmat: {a.name} and {b.name} cannot share container")
        return violations
