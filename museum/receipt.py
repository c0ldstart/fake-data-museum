"""Fictional grocery receipts."""

from datetime import datetime, timedelta

STORES = [
    "Greenleaf Market",
    "Corner Fresh",
    "Maple and Co Grocers",
    "Riverside Foods",
    "Sunrise Provisions",
]

# (name, unit price in paise)
ITEMS = [
    ("Whole milk 1L", 6200),
    ("Sourdough loaf", 18000),
    ("Bananas (6)", 4500),
    ("Free range eggs (12)", 32000),
    ("Basmati rice 1kg", 14000),
    ("Cheddar 200g", 21000),
    ("Tomatoes 500g", 6000),
    ("Dish soap 500ml", 9500),
    ("Dark chocolate bar", 12000),
    ("Oat milk 1L", 15000),
    ("Frozen peas 500g", 8800),
    ("Coffee beans 250g", 45000),
]

TAX_RATE_PERCENT = 5
BASE_TIME = datetime(2026, 1, 1, 8, 0)
DATE_FMT = "%Y-%m-%d %H:%M"


def generate(rng) -> dict:
    store = rng.choice(STORES)
    issued = BASE_TIME + timedelta(minutes=rng.randint(0, 60 * 24 * 300))
    number = str(rng.randint(10_000_000, 99_999_999))

    chosen = rng.sample(ITEMS, k=rng.randint(1, 6))
    items = []
    for name, price in chosen:
        quantity = rng.randint(1, 3)
        items.append({
            "name": name,
            "quantity": quantity,
            "unit_price_paise": price,
            "total_paise": quantity * price,
        })

    subtotal = sum(i["total_paise"] for i in items)
    tax = subtotal * TAX_RATE_PERCENT // 100
    return {
        "receipt_number": number,
        "store": store,
        "issued_at": issued.strftime(DATE_FMT),
        "items": items,
        "subtotal_paise": subtotal,
        "tax_paise": tax,
        "total_paise": subtotal + tax,
    }


def check(record: dict) -> list:
    """Returns a list of problems. An empty list means the receipt is consistent."""
    problems = []
    items = record["items"]
    if not items:
        problems.append("receipt has no items")
    for item in items:
        if item["quantity"] * item["unit_price_paise"] != item["total_paise"]:
            problems.append(f"line total wrong for {item['name']}")
    if sum(i["total_paise"] for i in items) != record["subtotal_paise"]:
        problems.append("subtotal does not match items")
    if record["tax_paise"] != record["subtotal_paise"] * TAX_RATE_PERCENT // 100:
        problems.append("tax does not match the tax rate")
    if record["total_paise"] != record["subtotal_paise"] + record["tax_paise"]:
        problems.append("total != subtotal + tax")
    return problems
