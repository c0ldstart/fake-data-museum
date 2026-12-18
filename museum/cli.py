"""Command-line entry point: generate receipts and write JSON plus an HTML gallery."""

import argparse
import json
import os
import random

from museum.receipt import check_consistency, generate_receipt
from museum.render import render_gallery


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Generate fictional receipts.")
    parser.add_argument("--count", type=int, default=10, help="how many receipts")
    parser.add_argument("--seed", type=int, default=0, help="same seed, same output")
    parser.add_argument("--out", default="out", help="output folder")
    args = parser.parse_args(argv)

    rng = random.Random(args.seed)
    receipts = [generate_receipt(rng) for _ in range(args.count)]

    problems = {r.receipt_number: check_consistency(r) for r in receipts}
    bad = {k: v for k, v in problems.items() if v}
    if bad:
        print("Inconsistent receipts found:", bad)
        return 1

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "receipts.json"), "w", encoding="utf-8") as f:
        json.dump([r.to_dict() for r in receipts], f, indent=2)
    with open(os.path.join(args.out, "gallery.html"), "w", encoding="utf-8") as f:
        f.write(render_gallery(receipts))

    print(f"Wrote {len(receipts)} receipts to {args.out}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
