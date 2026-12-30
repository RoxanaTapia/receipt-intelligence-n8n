"""Turn one batch PDF into a receipt row and its line items.

Story: a delivery run needs one checked record per file, even when the page is empty.
Steps:
1. Read the PDF text.
2. Parse vendor, date, currency, lines, and printed total.
3. Categorize each line and compare the line sum to the printed total.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

from batch_categorize import categorize_lines
from batch_extract import ExtractError, line_sum, parse_receipt_text, totals_match
from read_pdf import extract_pdf_text


def process_pdf(path: Path) -> dict:
    """Return the receipt row, line rows, and whether the file was skipped."""
    blank = {
        "file": path.name,
        "kind": "",
        "vendor": "",
        "date": "",
        "currency": "",
        "printed_total": "",
        "line_sum": "",
        "line_count": 0,
        "needs_review": "yes",
        "review_reason": "",
    }
    try:
        if path.stat().st_size == 0:
            raise ExtractError("PDF file is empty")
        # Step 1: read text, and keep going when a file is empty or not text.
        text = extract_pdf_text(path)
        # Step 2: parse the printed fields.
        parsed = parse_receipt_text(text)
    except (ExtractError, ValueError, OSError) as exc:
        blank["review_reason"] = str(exc)
        return {"receipt": blank, "lines": [], "skipped": True}

    # Step 3: categorize and verify the printed total.
    categorized = categorize_lines(parsed["line_items"])
    summed = line_sum(categorized)
    printed = Decimal(parsed["printed_total"])
    reasons: list[str] = []
    if not totals_match(summed, printed):
        reasons.append("printed total does not match line items")
    for line in categorized:
        expect = (Decimal(line["unit_price"]) * int(line["quantity"])).quantize(Decimal("0.01"))
        if Decimal(line["line_total"]) != expect:
            reasons.append(f"line total mismatch for {line['description']}")

    kind = "invoice" if "INVOICE" in path.name.upper() or "-invoice-" in path.name else "receipt"
    receipt = {
        "file": path.name,
        "kind": kind,
        "vendor": parsed["vendor"],
        "date": parsed["date"],
        "currency": parsed["currency"],
        "printed_total": parsed["printed_total"],
        "line_sum": f"{summed:.2f}",
        "line_count": len(categorized),
        "needs_review": "yes" if reasons else "no",
        "review_reason": "; ".join(reasons),
    }
    line_rows = []
    for line in categorized:
        line_rows.append(
            {
                "file": path.name,
                "vendor": parsed["vendor"],
                "date": parsed["date"],
                "currency": parsed["currency"],
                "description": line["description"],
                "quantity": line["quantity"],
                "unit_price": line["unit_price"],
                "line_total": line["line_total"],
                "category": line["category"],
            }
        )
    return {"receipt": receipt, "lines": line_rows, "skipped": False}
