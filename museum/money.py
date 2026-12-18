"""Money helpers. All amounts are stored as integer paise (1 rupee = 100 paise)."""


def format_money(paise: int) -> str:
    """Formats integer paise as a rupee string, for example 1234 -> '12.34'."""
    sign = "-" if paise < 0 else ""
    paise = abs(paise)
    return f"{sign}{paise // 100}.{paise % 100:02d}"
