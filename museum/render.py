"""Renders receipts as HTML cards and a gallery page."""

from html import escape

from museum.receipt import Receipt, format_money

CARD_CSS = """
body { font-family: Georgia, serif; background: #f4f1ea; margin: 0; padding: 24px; color: #222; }
h1 { font-weight: normal; letter-spacing: 0.04em; }
.gallery { display: flex; flex-wrap: wrap; gap: 20px; }
.card { background: #fff; width: 280px; padding: 18px; box-shadow: 0 1px 4px rgba(0,0,0,0.15);
        font-family: 'Courier New', monospace; font-size: 13px; }
.card .store { text-align: center; font-weight: bold; font-size: 15px; }
.card .meta { text-align: center; color: #666; margin: 4px 0 10px; }
.card table { width: 100%; border-collapse: collapse; }
.card td { padding: 2px 0; }
.card td.num { text-align: right; }
.card .rule { border-top: 1px dashed #999; margin: 8px 0; }
.card .total td { font-weight: bold; }
"""


def render_card(receipt: Receipt) -> str:
    rows = []
    for item in receipt.items:
        rows.append(
            "<tr>"
            f"<td>{escape(item.name)} x{item.quantity}</td>"
            f"<td class='num'>{format_money(item.total_paise)}</td>"
            "</tr>"
        )
    return (
        "<div class='card'>"
        f"<div class='store'>{escape(receipt.store)}</div>"
        f"<div class='meta'>#{escape(receipt.receipt_number)}<br>{escape(receipt.issued_at)}</div>"
        "<table>" + "".join(rows) + "</table>"
        "<div class='rule'></div>"
        "<table>"
        f"<tr><td>Subtotal</td><td class='num'>{format_money(receipt.subtotal_paise)}</td></tr>"
        f"<tr><td>Tax 5%</td><td class='num'>{format_money(receipt.tax_paise)}</td></tr>"
        f"<tr class='total'><td>Total</td><td class='num'>{format_money(receipt.total_paise)}</td></tr>"
        "</table>"
        "</div>"
    )


def render_gallery(receipts: list) -> str:
    cards = "\n".join(render_card(r) for r in receipts)
    return (
        "<!doctype html><html><head><meta charset='utf-8'>"
        "<title>Fake Data Museum: Receipts</title>"
        f"<style>{CARD_CSS}</style></head><body>"
        "<h1>Fake Data Museum: Receipts</h1>"
        "<p>Every record here is fictional.</p>"
        f"<div class='gallery'>{cards}</div>"
        "</body></html>"
    )
