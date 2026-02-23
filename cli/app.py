import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cli.commands import cmd_quote, cmd_route, cmd_comply, cmd_generate_docs, cmd_track


def build_parser():
    parser = argparse.ArgumentParser(
        prog="freightflow",
        description="FreightFlow — Intermodal Freight Logistics Planner"
    )
    sub = parser.add_subparsers(dest="command")

    # quote
    p_quote = sub.add_parser("quote", help="Get a shipping quote")
    p_quote.add_argument("--origin", required=True, help="Origin port code (e.g. CNSHA)")
    p_quote.add_argument("--dest", required=True, help="Destination port code (e.g. NLRTM)")
    p_quote.add_argument("--weight", type=float, required=True, help="Cargo weight in kg")
    p_quote.add_argument("--cargo-type", default="general")
    p_quote.add_argument("--value", type=float, default=0, help="Cargo value in USD")
    p_quote.add_argument("--modes", default=None, help="Comma-separated modes: ocean,air,truck,rail")
    p_quote.add_argument("--priority", default="cost", choices=["cost", "time", "emissions"])

    # route
    p_route = sub.add_parser("route", help="Find routes between ports")
    p_route.add_argument("--origin", required=True)
    p_route.add_argument("--dest", required=True)
    p_route.add_argument("--modes", default=None)
    p_route.add_argument("--priority", default="cost", choices=["cost", "time", "emissions"])

    # comply
    p_comply = sub.add_parser("comply", help="Check trade compliance")
    p_comply.add_argument("--hs-code", default=None)
    p_comply.add_argument("--origin", required=True, help="Origin country code")
    p_comply.add_argument("--dest", required=True, help="Destination country code")
    p_comply.add_argument("--value", type=float, default=None, help="Cargo value USD")

    # generate-docs
    p_docs = sub.add_parser("generate-docs", help="Generate shipping documents")
    p_docs.add_argument("--type", default="bol", choices=["bol", "invoice", "packing", "customs"])
    p_docs.add_argument("--origin", default=None)
    p_docs.add_argument("--dest", default=None)
    p_docs.add_argument("--shipment-id", default=None)

    # track
    p_track = sub.add_parser("track", help="Track a shipment")
    p_track.add_argument("--shipment-id", default=None)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    dispatch = {
        "quote": cmd_quote,
        "route": cmd_route,
        "comply": cmd_comply,
        "generate-docs": cmd_generate_docs,
        "track": cmd_track,
    }

    handler = dispatch.get(args.command)
    if handler:
        try:
            handler(args)
        except Exception as e:
            print(f"\nError: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
