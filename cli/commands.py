import sys
from datetime import date

from core.models import Shipment, Cargo, Port
from core.enums import TransportMode, CargoType, Incoterm, ShipmentStatus
from config.settings import get_settings
from routing.engine import RoutingEngine
from routing.optimizer import RouteOptimizer
from carriers.rate_engine import RateEngine
from cargo.classification import lookup_hs_code
from cargo.packing import ContainerPacker
from cargo.weight import calculate_chargeable_weight
from compliance.validators import validate_shipment
from compliance.customs import calculate_duty
from compliance.sanctions import SanctionsScreener
from documents.bill_of_lading import BillOfLadingGenerator
from documents.commercial_invoice import CommercialInvoiceGenerator
from documents.packing_list import PackingListGenerator
from documents.customs_declaration import CustomsDeclarationGenerator
from analytics.cost_analysis import LandedCostCalculator
from analytics.carbon import EmissionCalculator
from analytics.reports import ReportGenerator
from tracking.tracker import ShipmentTracker
from tracking.eta import ETACalculator

from cli.display import (
    print_header, print_section, print_route, print_route_detail,
    print_cost_breakdown, print_compliance_result, print_shipment_info
)


def _resolve_port(code):
    settings = get_settings()
    data = settings.ports.get(code)
    if not data:
        print(f"Unknown port code: {code}")
        sys.exit(1)
    return Port(
        code=code, name=data["name"], country=data["country"],
        lat=data["lat"], lon=data["lon"], timezone=data.get("timezone", "UTC")
    )


def _parse_modes(modes_str):
    if not modes_str:
        return None
    mapping = {"ocean": TransportMode.OCEAN, "air": TransportMode.AIR,
               "truck": TransportMode.TRUCK, "rail": TransportMode.RAIL}
    modes = []
    for m in modes_str.split(","):
        m = m.strip().lower()
        if m in mapping:
            modes.append(mapping[m])
    return modes or None


def cmd_quote(args):
    print_header("Freight Quote")

    origin = _resolve_port(args.origin)
    dest = _resolve_port(args.dest)

    cargo_type = CargoType.GENERAL
    if args.cargo_type:
        try:
            cargo_type = CargoType(args.cargo_type.lower())
        except ValueError:
            pass

    cargo = Cargo(
        description=f"{cargo_type.value} cargo",
        weight_kg=args.weight,
        cargo_type=cargo_type,
        value_usd=args.value or 0,
    )

    shipment = Shipment(origin=origin, destination=dest, cargo_items=[cargo])

    print_section("Shipment")
    print_shipment_info(shipment)

    engine = RoutingEngine()
    routes = engine.find_routes(args.origin, args.dest, allowed_modes=_parse_modes(args.modes))

    if not routes:
        print("\n  No routes found between these ports.")
        return

    rate_engine = RateEngine()
    for route in routes:
        for leg in route.legs:
            try:
                carrier_obj, rate_usd = rate_engine.get_best_rate(
                    leg.mode, cargo.weight_kg, leg.distance_km, cargo_type
                )
                leg.cost_usd = rate_usd
                if carrier_obj:
                    leg.carrier = carrier_obj.carrier
            except ValueError:
                pass

    emission_calc = EmissionCalculator()
    weight_tons = cargo.total_weight_kg / 1000
    for route in routes:
        result = emission_calc.calculate(route, weight_tons)
        for i, leg_data in enumerate(result["legs"]):
            route.legs[i].co2_kg = leg_data["co2_kg"]

    priority = args.priority if hasattr(args, "priority") and args.priority else "cost"
    optimizer = RouteOptimizer(priority=priority)
    sorted_routes = optimizer.optimize(routes)

    print_section(f"Routes (sorted by {priority})")
    for i, route in enumerate(sorted_routes[:5], 1):
        print_route(route, i)

    print_section("Best Route Detail")
    print_route_detail(sorted_routes[0])

    shipment.route = sorted_routes[0]
    cost_calc = LandedCostCalculator()
    breakdown = cost_calc.calculate(shipment)
    print_cost_breakdown(breakdown)


def cmd_route(args):
    print_header("Route Search")

    engine = RoutingEngine()
    routes = engine.find_routes(args.origin, args.dest, allowed_modes=_parse_modes(args.modes))

    if not routes:
        print("  No routes found.")
        return

    priority = args.priority or "cost"
    optimizer = RouteOptimizer(priority=priority)
    sorted_routes = optimizer.optimize(routes)

    print(f"\n  Found {len(sorted_routes)} routes from {args.origin} to {args.dest}\n")
    for i, route in enumerate(sorted_routes[:8], 1):
        print_route(route, i)

    if len(sorted_routes) > 0:
        print_section("Top Route")
        print_route_detail(sorted_routes[0])


def cmd_comply(args):
    print_header("Compliance Check")

    settings = get_settings()
    origin_country = args.origin
    dest_country = args.dest

    if args.hs_code:
        info = lookup_hs_code(args.hs_code)
        if info:
            desc, rate = info
            print(f"\n  HS Code: {args.hs_code}")
            print(f"  Description: {desc}")
            print(f"  Base duty rate: {rate * 100:.1f}%")
        else:
            print(f"\n  HS code {args.hs_code} not found in database")

    if args.value and args.hs_code:
        duty = calculate_duty(args.hs_code, args.value, dest_country, origin_country)
        print(f"  Estimated duty: ${duty:,.2f}")

    screener = SanctionsScreener()
    for cc in [origin_country, dest_country]:
        result = screener.screen_country(cc)
        if not result.passed:
            print(f"\n  SANCTIONS ALERT for {cc}:")
            for reason in result.reasons:
                print(f"    - {reason}")
        else:
            country_name = settings.countries.get(cc, {}).get("name", cc)
            print(f"\n  {country_name} ({cc}): Sanctions screening PASSED")


def cmd_generate_docs(args):
    print_header("Document Generation")

    # build a demo shipment for doc generation
    origin = _resolve_port(args.origin or "CNSHA")
    dest = _resolve_port(args.dest or "USNYC")

    cargo = Cargo(
        description="Electronic components",
        weight_kg=5000, quantity=100,
        length_cm=40, width_cm=30, height_cm=25,
        hs_code="85.17", value_usd=125000,
        cargo_type=CargoType.GENERAL,
    )

    shipment = Shipment(
        origin=origin, destination=dest, cargo_items=[cargo],
        shipper_name="Shenzhen Electronics Co., Ltd",
        consignee_name="TechImports LLC, New York",
        incoterm=Incoterm.CIF,
        booking_date=date.today(),
    )

    packer = ContainerPacker()
    shipment.containers = packer.pack(shipment.cargo_items)

    engine = RoutingEngine()
    routes = engine.find_routes(origin.code, dest.code)
    if routes:
        shipment.route = routes[0]

    generators = {
        "bol": BillOfLadingGenerator,
        "invoice": CommercialInvoiceGenerator,
        "packing": PackingListGenerator,
        "customs": CustomsDeclarationGenerator,
    }

    doc_type = args.type if hasattr(args, "type") and args.type else "bol"

    if doc_type not in generators:
        print(f"  Unknown document type: {doc_type}")
        print(f"  Available: {', '.join(generators.keys())}")
        return

    gen = generators[doc_type]()
    output = gen.generate(shipment)
    print(output)


def cmd_track(args):
    print_header("Shipment Tracking")

    # simulate tracking for a demo shipment
    origin = _resolve_port("CNSHA")
    dest = _resolve_port("NLRTM")
    cargo = Cargo(description="Machinery parts", weight_kg=12000, value_usd=85000)
    shipment = Shipment(
        shipment_id=args.shipment_id or "SHP-2026-DEMO1",
        origin=origin, destination=dest,
        cargo_items=[cargo], status=ShipmentStatus.IN_TRANSIT,
    )

    engine = RoutingEngine()
    routes = engine.find_routes("CNSHA", "NLRTM")
    if routes:
        shipment.route = routes[0]

    tracker = ShipmentTracker(shipment)
    tracker.record_event("booked", origin.name, "Booking confirmed", ShipmentStatus.BOOKED)
    tracker.record_event("picked_up", origin.name, "Cargo picked up from warehouse", ShipmentStatus.PICKED_UP)
    tracker.record_event("in_transit", origin.name, "Vessel departed Shanghai", ShipmentStatus.IN_TRANSIT)

    print_section("Shipment Info")
    print_shipment_info(shipment)

    print_section("Timeline")
    for event in tracker.get_timeline():
        ts = event.timestamp.strftime("%Y-%m-%d %H:%M")
        print(f"  [{ts}] {event.location}: {event.description}")

    print(f"\n  Progress: {tracker.get_progress_pct():.0f}%")

    if shipment.route:
        eta_calc = ETACalculator(shipment)
        eta = eta_calc.calculate_eta(date.today())
        print(f"  ETA: {eta.strftime('%d %b %Y')}")
