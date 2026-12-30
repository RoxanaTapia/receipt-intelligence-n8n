"""Run every PDF in a folder and write the delivery files.

Story: a delivery batch of receipts becomes CSV, Excel, and a summary.
Steps:
1. Read each PDF in name order.
2. Collect receipt rows, line rows, and review flags.
3. Write receipts.csv, receipts.xlsx, summary.json, and summary.md.
"""

from __future__ import annotations

import time
from pathlib import Path

from batch_export import (
    LINE_COLUMNS,
    RECEIPT_COLUMNS,
    category_totals,
    write_csv,
    write_excel,
    write_summary,
)
from process_pdf import process_pdf


def run_batch(input_dir: Path, output_dir: Path) -> dict:
    started = time.perf_counter()
    output_dir.mkdir(parents=True, exist_ok=True)
    pdf_paths = sorted(path for path in input_dir.iterdir() if path.suffix.lower() == ".pdf")

    receipts: list[dict] = []
    lines: list[dict] = []
    flagged_items: list[dict] = []
    skipped = 0

    for path in pdf_paths:
        # Step 1: read one PDF and keep the receipt row.
        record = process_pdf(path)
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

    # Step 3: write the delivery files.
    write_csv(output_dir / "receipts.csv", receipts, RECEIPT_COLUMNS)
    write_csv(output_dir / "line_items.csv", lines, LINE_COLUMNS)
    write_excel(output_dir / "receipts.xlsx", receipts, lines)
    write_summary(output_dir, summary)
    return summary
