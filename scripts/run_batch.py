"""Run a folder of text PDFs through extract, categorize, verify, and export.

Story: a delivery batch of receipts becomes CSV, Excel, and a summary.
Steps:
1. Read each PDF and pull selectable text.
2. Parse vendor, date, currency, lines, and printed total.
3. Categorize each line and compare the line sum to the printed total.
4. Write receipts.csv, receipts.xlsx, summary.json, and summary.md.
"""

from __future__ import annotations

import argparse
import sys
import time
from decimal import Decimal
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from batch_categorize import categorize_lines  # noqa: E402
from batch_export import (  # noqa: E402
    LINE_COLUMNS,
    RECEIPT_COLUMNS,
    category_totals,
    write_csv,
    write_excel,
    write_summary,
)
from batch_extract import ExtractError, line_sum, parse_receipt_text, totals_match  # noqa: E402
from pdf_text import extract_pdf_text  # noqa: E402


def run_batch(input_dir: Path, output_dir: Path) -> dict:
    started = time.perf_counter()
    output_dir.mkdir(parents=True, exist_ok=True)
    pdf_paths = sorted(path for path in input_dir.iterdir() if path.suffix.lower() == ".pdf")

    receipts: list[dict] = []
    lines: list[dict] = []
    flagged_items: list[dict] = []
    skipped = 0

    for path in pdf_paths:
        # Step 1: read text, and keep going when a file is empty or not text.
        record = _process_pdf(path)
        receipts.append(record["receipt"])
        lines.extend(record["lines"])
        if record["receipt"]["needs_review"] == "yes":
            flagged_items.append(
                {
                    "file": path.name,
                    "reason": record["receipt"]["review_reason"],
                    "printed_total": record["receipt"]["printed_total"],
                    "line_sum": record["receipt"]["line_sum"],
                }
            )
        if record["skipped"]:
            skipped += 1

    elapsed = round(time.perf_counter() - started, 3)
    summary = {
        "pdf_count": len(pdf_paths),
        "processed": len(pdf_paths) - skipped,
        "flagged": len(flagged_items),
        "skipped": skipped,
        "line_item_count": len(lines),
        "totals_by_category": category_totals(lines),
        "flagged_items": flagged_items,
        "elapsed_seconds": elapsed,
    }

    # Step 4: write the delivery files.
    write_csv(output_dir / "receipts.csv", receipts, RECEIPT_COLUMNS)
    write_csv(output_dir / "line_items.csv", lines, LINE_COLUMNS)
    write_excel(output_dir / "receipts.xlsx", receipts, lines)
    write_summary(output_dir, summary)
    return summary


def _process_pdf(path: Path) -> dict:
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
        # Step 2: parse the printed fields.
        text = extract_pdf_text(path)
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


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract, categorize, and export a PDF batch.")
    parser.add_argument("--input", type=Path, required=True, help="Directory of text PDFs")
    parser.add_argument("--output", type=Path, required=True, help="Directory for CSV and Excel")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if not args.input.is_dir():
        print(f"input directory not found: {args.input}", file=sys.stderr)
        return 2
    summary = run_batch(args.input, args.output)
    print(
        f"processed {summary['processed']} of {summary['pdf_count']} PDFs, "
        f"{summary['flagged']} flagged, {summary['elapsed_seconds']}s"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
