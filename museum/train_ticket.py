"""Fictional train tickets. Train names and stations are invented."""

from datetime import datetime, timedelta

from museum.names import full_name

STATIONS = [
    "Eastfield",
    "Port Harrow",
    "Lakeshore Junction",
    "Greyvale",
    "Amberton Central",
    "Millbrook Halt",
    "Saltmarsh",
    "Cedar Ford",
]

TRAINS = [
    "Night Mail 4417",
    "Coastal Express 2108",
    "Harbor Local 0932",
    "Northern Flyer 7751",
]

# Fare per minute of travel, in paise, by class.
CLASS_RATE_PAISE = {
    "Second Seating": 200,
    "Sleeper": 350,
    "Air Conditioned": 700,
}

BASE_TIME = datetime(2026, 1, 1, 6, 0)
DATE_FMT = "%Y-%m-%d %H:%M"


def generate(rng) -> dict:
    origin, destination = rng.sample(STATIONS, k=2)
    departs = BASE_TIME + timedelta(minutes=rng.randint(0, 60 * 24 * 300))
    duration = rng.randint(45, 600)
    arrives = departs + timedelta(minutes=duration)
    travel_class = rng.choice(list(CLASS_RATE_PAISE))
    coach = chr(ord("A") + rng.randint(0, 5))
    return {
        "pnr": str(rng.randint(1_000_000_000, 9_999_999_999)),
        "passenger": full_name(rng),
        "train": rng.choice(TRAINS),
        "from_station": origin,
        "to_station": destination,
        "departs_at": departs.strftime(DATE_FMT),
        "arrives_at": arrives.strftime(DATE_FMT),
        "duration_minutes": duration,
        "class": travel_class,
        "seat": f"Coach {coach}{rng.randint(1, 72)}",
        "fare_paise": duration * CLASS_RATE_PAISE[travel_class],
    }


def check(record: dict) -> list:
    problems = []
    if record["from_station"] == record["to_station"]:
        problems.append("origin and destination are the same")
    departs = datetime.strptime(record["departs_at"], DATE_FMT)
    arrives = datetime.strptime(record["arrives_at"], DATE_FMT)
    minutes = int((arrives - departs).total_seconds() // 60)
    if minutes != record["duration_minutes"]:
        problems.append("arrival time does not match the duration")
    rate = CLASS_RATE_PAISE.get(record["class"])
    if rate is None:
        problems.append(f"unknown class {record['class']!r}")
    elif record["fare_paise"] != record["duration_minutes"] * rate:
        problems.append("fare does not match duration and class")
    return problems
