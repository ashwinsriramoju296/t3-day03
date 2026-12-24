"""CLI for the Day 3 Track 3 product proofs."""
from __future__ import annotations

import argparse
import json

from . import bladewatch, ranretain, tableflow


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="t3d3.cli")
    sub = parser.add_subparsers(dest="product", required=True)
    p1 = sub.add_parser("ranretain")
    p1.add_argument("--data", required=True)
    p1.add_argument("--customer", required=True)
    p2 = sub.add_parser("bladewatch")
    p2.add_argument("--data", required=True)
    p2.add_argument("--record", required=True)
    p3 = sub.add_parser("tableflow")
    p3.add_argument("--data", required=True)
    p3.add_argument("--booking", required=True)
    args = parser.parse_args(argv)
    try:
        if args.product == "ranretain":
            result = ranretain.RanRetainModel.from_csv(args.data).predict(json.loads(args.customer))
        elif args.product == "bladewatch":
            result = bladewatch.BladeWatchModel.from_csv(args.data).predict(json.loads(args.record))
        else:
            result = tableflow.TableFlowModel.from_csv(args.data).predict(json.loads(args.booking))
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps(result, indent=2))
    return 0
