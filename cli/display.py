from utils.formatters import fmt_currency, fmt_weight, fmt_distance, fmt_days, fmt_co2


def print_header(title):
    width = max(len(title) + 4, 50)
    print("=" * width)
    print(f"  {title}")
    print("=" * width)


def print_section(title):
    print(f"\n--- {title} ---")


def print_route(route, index=None):
    prefix = f"Route {index}: " if index is not None else ""
    modes = ", ".join(m.value for m in route.modes_used)
    print(f"  {prefix}{fmt_distance(route.total_distance)}  |  "
          f"{fmt_days(route.total_transit_days)}  |  "
          f"{fmt_currency(route.total_cost)}  |  "
          f"{fmt_co2(route.total_co2)}  |  [{modes}]")


def print_route_detail(route):
    for i, leg in enumerate(route.legs, 1):
        carrier_name = leg.carrier.name if leg.carrier else "TBD"
        print(f"  Leg {i}: {leg.origin} -> {leg.destination}")
        print(f"         {leg.mode.value} via {carrier_name}")
        print(f"         {fmt_distance(leg.distance_km)}, {fmt_days(leg.transit_days)}, {fmt_currency(leg.cost_usd)}")


def print_cost_breakdown(breakdown):
    print_section("Cost Breakdown")
    for key, val in breakdown.items():
        if key == "total":
            print(f"  {'TOTAL':<30} {fmt_currency(val)}")
        else:
            label = key.replace("_", " ").title()
            print(f"  {label:<30} {fmt_currency(val)}")


def print_compliance_result(issues):
    if not issues:
        print("  PASSED - No compliance issues found")
        return
    for issue in issues:
        print(f"  [!] {issue}")


def print_shipment_info(shipment):
    print(f"  ID:          {shipment.shipment_id}")
    print(f"  Status:      {shipment.status.value}")
    print(f"  Origin:      {shipment.origin}")
    print(f"  Destination: {shipment.destination}")
    print(f"  Weight:      {fmt_weight(shipment.total_weight)}")
    print(f"  Value:       {fmt_currency(shipment.total_value)}")
    print(f"  Cargo items: {len(shipment.cargo_items)}")
    if shipment.has_hazmat:
        print("  *** HAZMAT SHIPMENT ***")
