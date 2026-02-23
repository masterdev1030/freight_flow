from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional
import uuid

from .enums import (
    TransportMode, CargoType, HazmatClass, ContainerSize,
    Incoterm, ShipmentStatus
)


@dataclass
class Port:
    code: str
    name: str
    country: str
    lat: float
    lon: float
    is_airport: bool = False
    timezone: str = "UTC"

    def __str__(self):
        return f"{self.name} ({self.code})"


@dataclass
class Cargo:
    description: str
    weight_kg: float
    length_cm: float = 0.0
    width_cm: float = 0.0
    height_cm: float = 0.0
    quantity: int = 1
    cargo_type: CargoType = CargoType.GENERAL
    hs_code: str = ""
    value_usd: float = 0.0
    hazmat_class: Optional[HazmatClass] = None
    hazmat_un_number: str = ""
    stackable: bool = True

    @property
    def volume_cbm(self):
        return (self.length_cm * self.width_cm * self.height_cm * self.quantity) / 1_000_000

    @property
    def total_weight_kg(self):
        return self.weight_kg * self.quantity


@dataclass
class Container:
    size: ContainerSize
    cargo_items: list = field(default_factory=list)
    seal_number: str = ""
    container_number: str = ""
    is_reefer: bool = False
    temperature_c: Optional[float] = None

    def total_weight(self):
        return sum(c.total_weight_kg for c in self.cargo_items)


@dataclass
class Carrier:
    id: str
    name: str
    mode: TransportMode
    scac_code: str = ""   # standard carrier alpha code
    contact_email: str = ""
    reliability_score: float = 0.85

    def __str__(self):
        return f"{self.name} [{self.mode.value}]"


@dataclass
class RouteLeg:
    origin: Port
    destination: Port
    mode: TransportMode
    carrier: Optional[Carrier] = None
    distance_km: float = 0.0
    transit_days: float = 0.0
    cost_usd: float = 0.0
    co2_kg: float = 0.0


@dataclass
class Route:
    legs: list[RouteLeg] = field(default_factory=list)

    @property
    def total_distance(self):
        return sum(leg.distance_km for leg in self.legs)

    @property
    def total_transit_days(self):
        return sum(leg.transit_days for leg in self.legs)

    @property
    def total_cost(self):
        return sum(leg.cost_usd for leg in self.legs)

    @property
    def total_co2(self):
        return sum(leg.co2_kg for leg in self.legs)

    @property
    def modes_used(self):
        return list(set(leg.mode for leg in self.legs))

    def add_leg(self, leg: RouteLeg):
        self.legs.append(leg)


def _gen_shipment_id():
    now = datetime.now()
    short = uuid.uuid4().hex[:5].upper()
    return f"SHP-{now.year}-{short}"


@dataclass
class Shipment:
    shipment_id: str = field(default_factory=_gen_shipment_id)
    origin: Optional[Port] = None
    destination: Optional[Port] = None
    cargo_items: list[Cargo] = field(default_factory=list)
    containers: list[Container] = field(default_factory=list)
    route: Optional[Route] = None
    incoterm: Incoterm = Incoterm.FOB
    status: ShipmentStatus = ShipmentStatus.DRAFT
    shipper_name: str = ""
    consignee_name: str = ""
    booking_date: Optional[date] = None
    estimated_departure: Optional[date] = None
    estimated_arrival: Optional[date] = None
    created_at: datetime = field(default_factory=datetime.now)

    @property
    def total_weight(self):
        return sum(c.total_weight_kg for c in self.cargo_items)

    @property
    def total_value(self):
        return sum(c.value_usd for c in self.cargo_items)

    @property
    def has_hazmat(self):
        return any(c.hazmat_class is not None for c in self.cargo_items)
