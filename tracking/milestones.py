from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from core.enums import ShipmentStatus, TransportMode


@dataclass
class MilestoneEvent:
    event_type: str
    timestamp: datetime
    location: str
    description: str
    shipment_status: ShipmentStatus


STANDARD_MILESTONES = {
    ShipmentStatus.DRAFT: "Draft created",
    ShipmentStatus.BOOKED: "Booking confirmed",
    ShipmentStatus.PICKED_UP: "Cargo picked up",
    ShipmentStatus.IN_TRANSIT: "In transit",
    ShipmentStatus.AT_PORT: "Arrived at port",
    ShipmentStatus.CUSTOMS_HOLD: "Customs hold",
    ShipmentStatus.OUT_FOR_DELIVERY: "Out for delivery",
    ShipmentStatus.DELIVERED: "Delivered",
    ShipmentStatus.CANCELLED: "Cancelled",
}


def get_milestone_sequence(mode: Optional[TransportMode]) -> list[ShipmentStatus]:
    base = [
        ShipmentStatus.DRAFT,
        ShipmentStatus.BOOKED,
        ShipmentStatus.PICKED_UP,
        ShipmentStatus.IN_TRANSIT,
    ]
    if mode and mode in (TransportMode.OCEAN, TransportMode.AIR):
        base.extend([ShipmentStatus.AT_PORT, ShipmentStatus.CUSTOMS_HOLD])
    base.extend([ShipmentStatus.OUT_FOR_DELIVERY, ShipmentStatus.DELIVERED])
    return base
