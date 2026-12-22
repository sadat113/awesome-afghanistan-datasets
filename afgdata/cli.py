"""Command-line interface for afgdata (`python -m afgdata <command>`)."""
from __future__ import annotations

import argparse
import json
import sys
from .client import AFGDatabase


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="afgdata", description="CLI for Awesome Afghanistan Datasets v5.0.0")
    parser.add_argument("--db", help="Optional path to afghanistan_datasets.sqlite")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("stats", help="Show database inventory counts")

    p_prov = sub.add_parser("provinces", help="List or search 34 provinces")
    p_prov.add_argument("--search", help="Filter by EN/Dari/Pashto name or P-code")

    p_near = sub.add_parser("nearest", help="Find nearest health/education/airport facilities to GPS coords")
    p_near.add_argument("--lat", type=float, required=True)
    p_near.add_argument("--lon", type=float, required=True)
    p_near.add_argument("--kind", choices=["health", "education", "airport"], default="health")
    p_near.add_argument("--limit", type=int, default=5)

    p_eq = sub.add_parser("earthquakes", help="Query USGS historical earthquakes")
    p_eq.add_argument("--province", help="Province name filter")
    p_eq.add_argument("--min-mag", type=float, default=5.0)
    p_eq.add_argument("--limit", type=int, default=10)

    p_pl = sub.add_parser("places", help="Search 47,050+ GeoNames places")
    p_pl.add_argument("query", help="Place name to search")
    p_pl.add_argument("--limit", type=int, default=10)

    p_sql = sub.add_parser("query", help="Run a read-only SQL SELECT query")
    p_sql.add_argument("sql", help="SELECT query string")

    args = parser.parse_args(argv)
    with AFGDatabase(args.db) as db:
        if args.cmd == "stats":
            res = db.stats()
        elif args.cmd == "provinces":
            res = db.provinces(search=args.search)
        elif args.cmd == "nearest":
            res = db.nearest_facilities(args.lat, args.lon, kind=args.kind, limit=args.limit)
        elif args.cmd == "earthquakes":
            res = db.earthquakes(province=args.province, min_mag=args.min_mag, limit=args.limit)
        elif args.cmd == "places":
            res = db.search_places(args.query, limit=args.limit)
        elif args.cmd == "query":
            res = db.query(args.sql)
        else:
            return 1
        print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
