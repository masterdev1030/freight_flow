from datetime import datetime

from core.models import Shipment
from core.enums import ShipmentStatus

from .milestones import MilestoneEvent, STANDARD_MILESTONES, get_milestone_sequence


class ShipmentTracker:
    def __init__(self, shipment: Shipment):
        self.shipment = shipment
        self._events: list[MilestoneEvent] = []

    def record_event(
        self,
        event_type: str,
        location: str,
        description: str,
        shipment_status: ShipmentStatus,
        timestamp: datetime | None = None,
    ) -> MilestoneEvent:
        ts = timestamp or datetime.now()
        event = MilestoneEvent(
            event_type=event_type,
            timestamp=ts,
            location=location,
            description=description,
            shipment_status=shipment_status,
        )
        self._events.append(event)
        self.shipment.status = shipment_status
        return event

    def get_current_status(self) -> MilestoneEvent | None:
        if not self._events:
            return None
        return max(self._events, key=lambda e: e.timestamp)

    def get_timeline(self) -> list[MilestoneEvent]:
        return sorted(self._events, key=lambda e: e.timestamp)

    def get_progress_pct(self) -> float:
        if not self.shipment.route or not self.shipment.route.legs:
            mode = None
        else:
            mode = self.shipment.route.legs[0].mode
        expected = get_milestone_sequence(mode) if mode else []
        if not expected:
            return 0.0
        occurred = {e.shipment_status for e in self._events}
        hit = sum(1 for s in expected if s in occurred)
        return round(100.0 * hit / len(expected), 1)
