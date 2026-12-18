"""Generates fictional grocery receipts from a seeded random generator.

All money is stored as integer paise (1 rupee = 100 paise) to avoid
floating point rounding errors.
"""

import random
from dataclasses import dataclass, field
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


@dataclass
class LineItem:
    name: str
    quantity: int
    unit_price_paise: int

    @property
    def total_paise(self) -> int:
        return self.quantity * self.unit_price_paise


@dataclass
class Receipt:
    receipt_number: str
    store: str
    issued_at: str
    items: list = field(default_factory=list)
    subtotal_paise: int = 0
    tax_paise: int = 0
    total_paise: int = 0

    def to_dict(self) -> dict:
        return {
            "receipt_number": self.receipt_number,
            "store": self.store,
            "issued_at": self.issued_at,
            "items": [
                {
                    "name": i.name,
                    "quantity": i.quantity,
                    "unit_price_paise": i.unit_price_paise,
                    "total_paise": i.total_paise,
                }
                for i in self.items
            ],
            "subtotal_paise": self.subtotal_paise,
            "tax_paise": self.tax_paise,
            "total_paise": self.total_paise,
        }


def format_money(paise: int) -> str:
    """Formats integer paise as a rupee string, for example 1234 -> '12.34'."""
    return f"{paise // 100}.{paise % 100:02d}"


def generate_receipt(rng: random.Random) -> Receipt:
    """Builds one receipt. The same rng state always gives the same receipt."""
    store = rng.choice(STORES)
    issued = BASE_TIME + timedelta(minutes=rng.randint(0, 60 * 24 * 300))
    number = f"{rng.randint(10_000_000, 99_999_999)}"

    chosen = rng.sample(ITEMS, k=rng.randint(1, 6))
    items = [
        LineItem(name=name, quantity=rng.randint(1, 3), unit_price_paise=price)
        for name, price in chosen
    ]

    subtotal = sum(i.total_paise for i in items)
    tax = subtotal * TAX_RATE_PERCENT // 100
    total = subtotal + tax

    return Receipt(
        receipt_number=number,
        store=store,
        issued_at=issued.strftime("%Y-%m-%d %H:%M"),
        items=items,
        subtotal_paise=subtotal,
        tax_paise=tax,
        total_paise=total,
    )


def check_consistency(receipt: Receipt) -> list:
    """Returns a list of problems. An empty list means the receipt is consistent."""
    problems = []
    if not receipt.items:
        problems.append("receipt has no items")
    subtotal = sum(i.total_paise for i in receipt.items)
    if subtotal != receipt.subtotal_paise:
        problems.append(f"subtotal {receipt.subtotal_paise} != items sum {subtotal}")
    if receipt.tax_paise != receipt.subtotal_paise * TAX_RATE_PERCENT // 100:
        problems.append("tax does not match the tax rate")
    if receipt.total_paise != receipt.subtotal_paise + receipt.tax_paise:
        problems.append("total != subtotal + tax")
    return problems
