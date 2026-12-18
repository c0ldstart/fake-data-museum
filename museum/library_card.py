"""Fictional library membership cards."""

import re
from datetime import datetime, timedelta

from museum.names import full_name

LIBRARIES = [
    "Northgate Public Library",
    "Harbor Street Library",
    "Elm Park Branch Library",
    "Westbrook Community Library",
]

BASE_DATE = datetime(2024, 1, 1)
DATE_FMT = "%Y-%m-%d"
CARD_NUMBER_RE = re.compile(r"^LIB-\d{8}$")


def generate(rng) -> dict:
    member_since = BASE_DATE + timedelta(days=rng.randint(0, 900))
    years = rng.randint(1, 5)
    expires = member_since + timedelta(days=365 * years)
    return {
        "holder": full_name(rng),
        "card_number": f"LIB-{rng.randint(10_000_000, 99_999_999)}",
        "library": rng.choice(LIBRARIES),
        "member_since": member_since.strftime(DATE_FMT),
        "expires": expires.strftime(DATE_FMT),
        "loans_allowed": rng.randint(3, 15),
    }


def check(record: dict) -> list:
    problems = []
    if not record["holder"].strip():
        problems.append("holder name is empty")
    if not CARD_NUMBER_RE.match(record["card_number"]):
        problems.append("card number has the wrong format")
    if record["expires"] <= record["member_since"]:
        problems.append("card expires before it was issued")
    if record["loans_allowed"] < 1:
        problems.append("loans allowed must be at least 1")
    return problems
