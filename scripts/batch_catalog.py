"""Deterministic receipt and invoice fixtures for 25-PDF and 100-PDF batches.

Story: a delivery run needs a repeatable mix of vendors, dates, tax, and
categories, plus a few printed totals that do not match the lines.
Steps:
1. Pick a vendor, date, currency, and kind from the index.
2. Build line items that cover food, snacks, drinks, household, and other.
3. Mark every mismatch_every document so review-flagging has a known case.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

MONEY = Decimal("0.01")
START = date(2026, 1, 6)
MISMATCH_EVERY = 12

VENDORS = (
    "Linden Corner Market",
    "Harbor Street Grocer",
    "North Dock Pantry",
    "Cedarholm Cafe Supply",
    "Mapleford Office Mart",
    "Redclay Household",
    "West Larkspur Foods",
    "Brindleford Station Shop",
)

CURRENCIES = ("EUR", "USD", "GBP")

# description, unit price, category from docs/categorization-schema.md
CATALOG = (
    ("Tomaten", "1.49", "food"),
    ("Brot", "2.20", "food"),
    ("Milch", "1.15", "food"),
    ("Joghurt", "0.89", "food"),
    ("Nudeln", "1.35", "food"),
    ("Kaese", "3.40", "food"),
    ("Haehnchen", "5.60", "food"),
    ("CHIPS PAPRIKA", "1.99", "snacks"),
    ("Schokolade", "1.75", "snacks"),
    ("Kekse", "2.10", "snacks"),
    ("APFELSAFT", "1.78", "drinks"),
    ("Wasser", "0.69", "drinks"),
    ("Cola", "1.25", "drinks"),
    ("Kaffee", "4.50", "drinks"),
    ("Tee", "2.30", "drinks"),
    ("Spuelmittel", "2.45", "household"),
    ("Waschmittel", "6.90", "household"),
    ("Kuechenrolle", "2.15", "household"),
    ("Shampoo", "3.80", "household"),
    ("Seife", "1.20", "household"),
    ("PFAND", "0.25", "other"),
    ("Gift card", "10.00", "other"),
)

VAT_RATES = (Decimal("0.07"), Decimal("0.19"), Decimal("0.20"))


def money(value: Decimal | str | int) -> Decimal:
    return Decimal(value).quantize(MONEY)


def mismatch_indexes(count: int) -> list[int]:
    """1-based indexes whose printed total will not match the line sum."""
    return [index for index in range(1, count + 1) if index % MISMATCH_EVERY == 0]


def build_document(index: int, count: int) -> dict:
    """Build one fictional receipt or invoice. index is 1-based."""
    if index < 1 or index > count:
        raise ValueError(f"index {index} is outside 1..{count}")
    kind = "invoice" if index % 5 == 0 else "receipt"
    vendor = VENDORS[(index - 1) % len(VENDORS)]
    currency = CURRENCIES[(index - 1) % len(CURRENCIES)]
    issued = START + timedelta(days=(index - 1) % 80)
    vat_rate = VAT_RATES[(index - 1) % len(VAT_RATES)]
    lines = _lines_for(index)
    line_sum = sum((money(line["line_total"]) for line in lines), Decimal("0.00"))
    vat_amount = money(line_sum * vat_rate / (Decimal("1") + vat_rate))
    mismatch = index % MISMATCH_EVERY == 0
    printed = line_sum + (Decimal("1.00") if mismatch else Decimal("0.00"))
    width = 3 if count >= 100 else 2
    stem = f"{index:0{width}d}-{kind}-{_slug(vendor)}"
    return {
        "file": f"{stem}.pdf",
        "kind": kind,
        "vendor": vendor,
        "date": issued.isoformat(),
        "currency": currency,
        "vat_rate": f"{(vat_rate * 100):.0f}",
        "vat_amount": f"{vat_amount:.2f}",
        "line_items": lines,
        "line_sum": f"{line_sum:.2f}",
        "printed_total": f"{printed:.2f}",
        "mismatch": mismatch,
        "document_id": f"{kind[:3].upper()}-{index:04d}",
    }


def build_batch(count: int) -> list[dict]:
    if count not in (25, 100):
        raise ValueError("batch size must be 25 or 100")
    return [build_document(index, count) for index in range(1, count + 1)]


def render_lines(document: dict) -> list[str]:
    """Turn a document dict into the text lines drawn on the PDF."""
    heading = "SAMPLE INVOICE" if document["kind"] == "invoice" else "SAMPLE RECEIPT"
    rows = [
        heading,
        "Fictional sample for batch delivery tests",
        f"Document: {document['document_id']}",
        f"Vendor: {document['vendor']}",
        f"Date: {document['date']}",
        f"Currency: {document['currency']}",
        "",
        "LINE | qty | description | unit_price | line_total",
    ]
    for line in document["line_items"]:
        rows.append(
            "LINE | {quantity} | {description} | {unit_price} | {line_total}".format(**line)
        )
    rows.extend(
        [
            "",
            f"VAT {document['vat_rate']}% included: {document['vat_amount']}",
            f"Printed total: {document['printed_total']} {document['currency']}",
        ]
    )
    return rows


def _lines_for(index: int) -> list[dict]:
    count = 4 + (index % 3)
    lines: list[dict] = []
    for offset in range(count):
        description, unit_price, category = CATALOG[(index + offset * 3) % len(CATALOG)]
        quantity = 1 + ((index + offset) % 3)
        unit = money(unit_price)
        line_total = money(unit * quantity)
        lines.append(
            {
                "description": description,
                "quantity": quantity,
                "unit_price": f"{unit:.2f}",
                "line_total": f"{line_total:.2f}",
                "category": category,
            }
        )
    return lines


def _slug(name: str) -> str:
    return "-".join(part.lower() for part in name.split())
