from core.models import Cargo, Container
from core.enums import ContainerSize
from core.constants import CONTAINER_SPECS

_SIZES = [ContainerSize.TEU_20, ContainerSize.FEU_40, ContainerSize.FEU_40HC]


class ContainerPacker:
    def pack(self, cargo_items: list[Cargo]) -> list[Container]:
        if not cargo_items:
            return []

        items = sorted(cargo_items, key=lambda c: c.total_weight_kg, reverse=True)
        containers: list[Container] = []

        for item in items:
            placed = False
            for cont in containers:
                if self._fits(cont, item):
                    cont.cargo_items.append(item)
                    placed = True
                    break
            if not placed:
                cont = self._new_container_for(item)
                cont.cargo_items.append(item)
                containers.append(cont)

        return containers

    def _fits(self, container: Container, cargo: Cargo) -> bool:
        spec = CONTAINER_SPECS[container.size]
        current_weight = sum(c.total_weight_kg for c in container.cargo_items)
        if current_weight + cargo.total_weight_kg > spec["max_payload_kg"]:
            return False
        current_cbm = sum(c.volume_cbm for c in container.cargo_items)
        if current_cbm + cargo.volume_cbm > spec["cbm"]:
            return False
        return True

    def _new_container_for(self, cargo: Cargo) -> Container:
        for size in _SIZES:
            spec = CONTAINER_SPECS[size]
            if cargo.total_weight_kg <= spec["max_payload_kg"] and cargo.volume_cbm <= spec["cbm"]:
                return Container(size=size)
        return Container(size=ContainerSize.FEU_40HC)
