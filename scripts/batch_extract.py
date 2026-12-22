"""Parse vendor, date, currency, lines, and printed total from batch PDF text.

The parser is deterministic and offline. A later hosted AI extractor can
replace parse_receipt_text if the same fields come back.
"""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

from batch_catalog import MONEY, money

FIELD = re.compile(r"^(Vendor|Date|Currency|Document|Printed total):\s*(.+)$")
LINE = re.compile(
    r"^LINE\s*\|\s*(\d+)\s*\|\s*(.+?)\s*\|\s*([0-9]+(?:\.[0-9]{2})?)\s*\|\s*"
    r"([0-9]+(?:\.[0-9]{2})?)\s*$"
)
TOTAL = re.compile(r"^Printed total:\s*([0-9]+(?:\.[0-9]{2})?)\s+([A-Z]{3})\s*$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class ExtractError(ValueError):
    """The PDF text is missing a required receipt field."""


def parse_receipt_text(text: str) -> dict:
    """Read one generated receipt or invoice from extracted PDF text."""
    if not text or not text.strip():
        raise ExtractError("PDF has no selectable text")

    fields: dict[str, str] = {}
    lines: list[dict] = []
    printed_total = ""
    currency_from_total = ""

    for raw in text.splitlines():
        row = " ".join(raw.split())
        if not row:
            continue
        total_match = TOTAL.match(row)
        if total_match:
            printed_total = total_match.group(1)
            currency_from_total = total_match.group(2)
            continue
        field_match = FIELD.match(row)
        if field_match:
            fields[field_match.group(1)] = field_match.group(2).strip()
            continue
        line_match = LINE.match(row)
        if line_match:
            quantity = int(line_match.group(1))
            unit_price = _amount(line_match.group(3), "unit price")
            line_total = _amount(line_match.group(4), "line total")
            lines.append(
                {
                    "description": line_match.group(2).strip(),
                    "quantity": quantity,
                    "unit_price": f"{unit_price:.2f}",
                    "line_total": f"{line_total:.2f}",
                }
            )

    vendor = fields.get("Vendor", "").strip()
    issued = fields.get("Date", "").strip()
    currency = fields.get("Currency", "").strip() or currency_from_total
    if not vendor:
        raise ExtractError("missing vendor")
    if not DATE.match(issued):
        raise ExtractError("missing or invalid date")
    if currency not in {"EUR", "USD", "GBP"}:
        raise ExtractError("missing or invalid currency")
    if not lines:
        raise ExtractError("no line items")
    if not printed_total and fields.get("Printed total"):
        printed_total = fields["Printed total"].split()[0]
    if not printed_total:
        raise ExtractError("missing printed total")

    return {
        "vendor": vendor,
        "date": issued,
        "currency": currency,
        "line_items": lines,
        "printed_total": f"{_amount(printed_total, 'printed total'):.2f}",
        "document_id": fields.get("Document", ""),
    }


def line_sum(lines: list[dict]) -> Decimal:
    total = Decimal("0.00")
    for line in lines:
        total += money(line["line_total"])
    return total


def totals_match(line_total: Decimal, printed_total: Decimal, tolerance: Decimal = MONEY) -> bool:
    return abs(line_total - printed_total) <= tolerance


def _amount(value: str, label: str) -> Decimal:
    try:
        amount = Decimal(value)
    except InvalidOperation as exc:
        raise ExtractError(f"invalid {label}") from exc
    return amount.quantize(MONEY)
