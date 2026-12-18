"""Renders records as HTML cards, a filterable gallery, or a single-record page."""

from html import escape

from museum.core import LABELS
from museum.money import format_money

CSS = """
body { font-family: Georgia, serif; background: #f4f1ea; margin: 0; padding: 24px; color: #222; }
h1 { font-weight: normal; letter-spacing: 0.04em; }
[hidden] { display: none !important; }
.filters { margin: 12px 0 20px; }
.filters button { font-family: Georgia, serif; padding: 6px 12px; margin-right: 6px;
                  border: 1px solid #888; background: #fff; cursor: pointer; }
.filters button.on { background: #222; color: #fff; }
.gallery { display: flex; flex-wrap: wrap; gap: 20px; }
.card { background: #fff; width: 280px; padding: 18px; box-shadow: 0 1px 4px rgba(0,0,0,0.15);
        font-size: 13px; border-top: 6px solid #999; }
.card.receipt { font-family: 'Courier New', monospace; border-top-color: #7a6a4f; }
.card.library_card { font-family: Georgia, serif; border-top-color: #2f6b4f; }
.card.train_ticket { font-family: Arial, sans-serif; border-top-color: #2d4f8a; }
.card .head { text-align: center; font-weight: bold; font-size: 15px; }
.card .sub { text-align: center; color: #666; margin: 4px 0 10px; }
.card table { width: 100%; border-collapse: collapse; }
.card td { padding: 2px 0; vertical-align: top; }
.card td.num { text-align: right; }
.card .rule { border-top: 1px dashed #999; margin: 8px 0; }
.card .total td { font-weight: bold; }
.card .route { text-align: center; font-size: 15px; margin: 6px 0 10px; }
.card .rid { color: #aaa; font-size: 11px; margin-top: 10px; text-align: right; }
"""


def _receipt(r: dict) -> str:
    rows = "".join(
        "<tr>"
        f"<td>{escape(i['name'])} x{i['quantity']}</td>"
        f"<td class='num'>{format_money(i['total_paise'])}</td>"
        "</tr>"
        for i in r["items"]
    )
    return (
        f"<div class='head'>{escape(r['store'])}</div>"
        f"<div class='sub'>#{escape(r['receipt_number'])}<br>{escape(r['issued_at'])}</div>"
        f"<table>{rows}</table>"
        "<div class='rule'></div>"
        "<table>"
        f"<tr><td>Subtotal</td><td class='num'>{format_money(r['subtotal_paise'])}</td></tr>"
        f"<tr><td>Tax 5%</td><td class='num'>{format_money(r['tax_paise'])}</td></tr>"
        f"<tr class='total'><td>Total</td><td class='num'>{format_money(r['total_paise'])}</td></tr>"
        "</table>"
    )


def _library_card(c: dict) -> str:
    return (
        f"<div class='head'>{escape(c['library'])}</div>"
        f"<div class='sub'>Library card</div>"
        f"<div class='route'>{escape(c['holder'])}</div>"
        "<table>"
        f"<tr><td>Card number</td><td class='num'>{escape(c['card_number'])}</td></tr>"
        f"<tr><td>Member since</td><td class='num'>{escape(c['member_since'])}</td></tr>"
        f"<tr><td>Expires</td><td class='num'>{escape(c['expires'])}</td></tr>"
        f"<tr><td>Loans allowed</td><td class='num'>{c['loans_allowed']}</td></tr>"
        "</table>"
    )


def _train_ticket(t: dict) -> str:
    return (
        f"<div class='head'>{escape(t['train'])}</div>"
        f"<div class='route'>{escape(t['from_station'])} to {escape(t['to_station'])}</div>"
        "<table>"
        f"<tr><td>Departs</td><td class='num'>{escape(t['departs_at'])}</td></tr>"
        f"<tr><td>Arrives</td><td class='num'>{escape(t['arrives_at'])}</td></tr>"
        f"<tr><td>Class</td><td class='num'>{escape(t['class'])}</td></tr>"
        f"<tr><td>Seat</td><td class='num'>{escape(t['seat'])}</td></tr>"
        f"<tr><td>Passenger</td><td class='num'>{escape(t['passenger'])}</td></tr>"
        f"<tr><td>PNR</td><td class='num'>{escape(t['pnr'])}</td></tr>"
        f"<tr class='total'><td>Fare</td><td class='num'>{format_money(t['fare_paise'])}</td></tr>"
        "</table>"
    )


RENDERERS = {
    "receipt": _receipt,
    "library_card": _library_card,
    "train_ticket": _train_ticket,
}


def render_card(record: dict) -> str:
    kind = record["kind"]
    return (
        f"<div class='card {kind}' data-kind='{kind}'>"
        f"{RENDERERS[kind](record)}"
        f"<div class='rid'>{escape(record['id'])}</div>"
        "</div>"
    )


def _page(title: str, body: str) -> str:
    return (
        "<!doctype html><html><head><meta charset='utf-8'>"
        f"<title>{escape(title)}</title><style>{CSS}</style></head>"
        f"<body>{body}</body></html>"
    )


def render_gallery(records: list) -> str:
    buttons = ["<button data-filter='all' class='on'>All</button>"]
    for kind, label in LABELS.items():
        count = sum(1 for r in records if r["kind"] == kind)
        buttons.append(f"<button data-filter='{kind}'>{label} ({count})</button>")
    script = (
        "<script>"
        "document.querySelectorAll('.filters button').forEach(function (b) {"
        "  b.addEventListener('click', function () {"
        "    document.querySelectorAll('.filters button')"
        "      .forEach(function (x) { x.classList.toggle('on', x === b); });"
        "    var f = b.dataset.filter;"
        "    document.querySelectorAll('.card').forEach(function (c) {"
        "      c.hidden = f !== 'all' && c.dataset.kind !== f;"
        "    });"
        "  });"
        "});"
        "</script>"
    )
    body = (
        "<h1>Fake Data Museum</h1>"
        "<p>Every record here is fictional.</p>"
        f"<div class='filters'>{''.join(buttons)}</div>"
        f"<div class='gallery'>{''.join(render_card(r) for r in records)}</div>"
        f"{script}"
    )
    return _page("Fake Data Museum", body)


def render_single(record: dict) -> str:
    return _page(record["id"], f"<div class='gallery'>{render_card(record)}</div>")
