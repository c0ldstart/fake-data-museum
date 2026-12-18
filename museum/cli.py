"""Command-line entry point.

  generate  make records of one or more kinds and write JSON plus a gallery page
  show      rebuild one record from its ID and print it, optionally as an HTML page
"""

import argparse
import json
import os
import sys

from museum.core import TEMPLATES, generate, problems, regenerate
from museum.render import render_gallery, render_single


def cmd_generate(args) -> int:
    kinds = [k.strip() for k in args.kinds.split(",") if k.strip()]
    unknown = [k for k in kinds if k not in TEMPLATES]
    if unknown:
        print(f"Unknown kinds: {', '.join(unknown)}. Choose from: {', '.join(TEMPLATES)}",
              file=sys.stderr)
        return 2

    records = [generate(kind, args.seed, i) for kind in kinds for i in range(args.count)]

    bad = {r["id"]: problems(r) for r in records if problems(r)}
    if bad:
        print("Inconsistent records found, nothing written:", bad, file=sys.stderr)
        return 1

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "records.json"), "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)
    with open(os.path.join(args.out, "gallery.html"), "w", encoding="utf-8") as f:
        f.write(render_gallery(records))

    print(f"Wrote {len(records)} records to {args.out}/")
    return 0


def cmd_show(args) -> int:
    try:
        record = regenerate(args.id)
    except ValueError as err:
        print(err, file=sys.stderr)
        return 2

    if problems(record):
        print("Warning, this record is inconsistent:", problems(record), file=sys.stderr)
    print(json.dumps(record, indent=2))

    if args.html:
        with open(args.html, "w", encoding="utf-8") as f:
            f.write(render_single(record))
        print(f"Wrote {args.html}", file=sys.stderr)
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="museum", description="Generate fictional records.")
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="generate records")
    gen.add_argument("--kinds", default="receipt,library_card,train_ticket",
                     help="comma-separated kinds to generate")
    gen.add_argument("--count", type=int, default=10, help="records per kind")
    gen.add_argument("--seed", type=int, default=0, help="same seed, same output")
    gen.add_argument("--out", default="out", help="output folder")
    gen.set_defaults(func=cmd_generate)

    show = sub.add_parser("show", help="rebuild one record from its id")
    show.add_argument("id", help="for example receipt-42-3")
    show.add_argument("--html", metavar="FILE", help="also write the record as an HTML page")
    show.set_defaults(func=cmd_show)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
