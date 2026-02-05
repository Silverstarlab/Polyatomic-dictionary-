from __future__ import annotations

import argparse
import json
from .client import PolyatomicDB

def main() -> None:
    p = argparse.ArgumentParser(prog="polyatomicdb", description="Offline polyatomic molecules database CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("search", help="Full-text search")
    s.add_argument("query", type=str)
    s.add_argument("--limit", type=int, default=25)

    f = sub.add_parser("formula", help="Lookup by formula")
    f.add_argument("formula", type=str)

    e = sub.add_parser("elements", help="Filter by required elements")
    e.add_argument("elements", nargs="+", type=str)
    e.add_argument("--limit", type=int, default=100)

    args = p.parse_args()
    with PolyatomicDB() as db:
        if args.cmd == "search":
            out = db.search(args.query, limit=args.limit)
        elif args.cmd == "formula":
            out = db.get_by_formula(args.formula)
        else:
            out = db.filter_by_elements(args.elements, limit=args.limit)

    print(json.dumps([{
        "id": m.id,
        "class": m.class_,
        "name": m.name,
        "canonical_formula": m.canonical_formula,
        "molar_mass": m.molar_mass,
        "parse_quality": m.parse_quality,
    } for m in out], indent=2))

if __name__ == "__main__":
    main()
