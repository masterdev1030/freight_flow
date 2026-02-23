from core.models import Carrier


class CarrierPerformance:
    def score_carrier(
        self,
        carrier: Carrier,
        actual_transit_days: float,
        quoted_transit_days: float,
    ) -> float:
        reliability = carrier.reliability_score * 40
        if quoted_transit_days <= 0:
            consistency = 40.0
        elif actual_transit_days <= quoted_transit_days:
            consistency = 40.0
        else:
            overage = actual_transit_days - quoted_transit_days
            penalty = min(40, overage / quoted_transit_days * 40)
            consistency = 40 - penalty
        cost_score = 20.0
        raw = reliability + consistency + cost_score
        return min(100.0, max(0.0, raw))

    def rank_carriers(
        self,
        carriers_with_data: list[tuple[Carrier, float, float]],
    ) -> list[tuple[Carrier, float]]:
        scored = [
            (c, self.score_carrier(c, actual, quoted))
            for c, actual, quoted in carriers_with_data
        ]
        return sorted(scored, key=lambda x: x[1], reverse=True)
