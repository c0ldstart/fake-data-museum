"""Record kinds and deterministic record IDs.

A record ID looks like "<kind>-<seed>-<index>", for example "receipt-42-3".
Each record is generated from its own seeded generator, so any single record
can be rebuilt from its ID alone, without generating the others.
"""

import random
import re

from museum import library_card, receipt, train_ticket

TEMPLATES = {
    "receipt": receipt,
    "library_card": library_card,
    "train_ticket": train_ticket,
}

LABELS = {
    "receipt": "Receipts",
    "library_card": "Library cards",
    "train_ticket": "Train tickets",
}

_ID_RE = re.compile(r"^(receipt|library_card|train_ticket)-(\d+)-(\d+)$")


def make_id(kind: str, seed: int, index: int) -> str:
    return f"{kind}-{seed}-{index}"


def parse_id(record_id: str):
    match = _ID_RE.match(record_id)
    if not match:
        raise ValueError(f"not a valid record id: {record_id!r}")
    return match.group(1), int(match.group(2)), int(match.group(3))


def generate(kind: str, seed: int, index: int) -> dict:
    if kind not in TEMPLATES:
        raise ValueError(f"unknown record kind: {kind!r}")
    rng = random.Random(f"{kind}:{seed}:{index}")
    record = TEMPLATES[kind].generate(rng)
    record["id"] = make_id(kind, seed, index)
    record["kind"] = kind
    return record


def regenerate(record_id: str) -> dict:
    kind, seed, index = parse_id(record_id)
    return generate(kind, seed, index)


def problems(record: dict) -> list:
    return TEMPLATES[record["kind"]].check(record)
