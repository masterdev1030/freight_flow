from collections import namedtuple
from datetime import datetime

from core.enums import ShipmentStatus

from .tracker import ShipmentTracker

Alert = namedtuple("Alert", ["severity", "message", "timestamp"])


class AlertManager:
    def __init__(self, expected_milestone_dates: dict[str, datetime] | None = None):
        self.expected_milestone_dates = expected_milestone_dates or {}

    def generate_alerts(
        self,
        tracker: ShipmentTracker,
        missing_documents: bool = False,
    ) -> list[Alert]:
        alerts: list[Alert] = []
        now = datetime.now()

        for event in tracker.get_timeline():
            if event.shipment_status == ShipmentStatus.CUSTOMS_HOLD:
                alerts.append(Alert("warning", "Customs hold - review required", event.timestamp))

            key = f"{event.event_type}_{event.shipment_status.value}"
            expected = self.expected_milestone_dates.get(key)
            if expected and event.timestamp > expected:
                delay_days = (event.timestamp - expected).days
                alerts.append(
                    Alert(
                        "critical" if delay_days > 3 else "warning",
                        f"Milestone delayed by {delay_days} day(s): {event.description}",
                        event.timestamp,
                    )
                )

        if (
            tracker.shipment.status not in (ShipmentStatus.DELIVERED, ShipmentStatus.CANCELLED)
            and missing_documents
        ):
            alerts.append(
                Alert(
                    "info",
                    "Missing documents - BOL and invoice typically required",
                    now,
                )
            )

        return sorted(alerts, key=lambda a: a.timestamp)
