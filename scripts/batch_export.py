"""Write CSV, Excel, and a delivery summary for one batch run."""

from __future__ import annotations

import csv
import json
from decimal import Decimal
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

RECEIPT_COLUMNS = (
    "file",
    "kind",
    "vendor",
    "date",
    "currency",
    "printed_total",
    "line_sum",
    "line_count",
    "needs_review",
    "review_reason",
)
LINE_COLUMNS = (
    "file",
    "vendor",
    "date",
    "currency",
    "description",
    "quantity",
    "unit_price",
    "line_total",
    "category",
)
HEADER_FILL = PatternFill("solid", fgColor="243044")
HEADER_FONT = Font(bold=True, color="FFFFFF")
REVIEW_FILL = PatternFill("solid", fgColor="F4D6D6")


def write_csv(path: Path, rows: list[dict], columns: tuple[str, ...]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(columns), extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column, "") for column in columns})


def write_excel(path: Path, receipts: list[dict], lines: list[dict]) -> None:
    workbook = Workbook()
    receipt_sheet = workbook.active
    receipt_sheet.title = "receipts"
    _fill_sheet(receipt_sheet, receipts, RECEIPT_COLUMNS, review_key="needs_review")
    line_sheet = workbook.create_sheet("line_items")
    _fill_sheet(line_sheet, lines, LINE_COLUMNS)
    workbook.save(path)


def write_summary(output_dir: Path, summary: dict) -> None:
    json_path = output_dir / "summary.json"
    json_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    markdown = [
        "# Batch delivery summary",
        "",
        f"- PDFs found: {summary['pdf_count']}",
        f"- Processed: {summary['processed']}",
        f"- Flagged for review: {summary['flagged']}",
        f"- Skipped: {summary['skipped']}",
        f"- Line items: {summary['line_item_count']}",
        f"- Elapsed seconds: {summary['elapsed_seconds']}",
        "",
        "## Totals by category",
        "",
        "| Category | Amount |",
        "| --- | --- |",
    ]
    for category, amount in summary["totals_by_category"].items():
        markdown.append(f"| {category} | {amount} |")
    markdown.extend(["", "## Flagged items", ""])
    if summary["flagged_items"]:
        markdown.extend(["| File | Reason |", "| --- | --- |"])
        for item in summary["flagged_items"]:
            markdown.append(f"| {item['file']} | {item['reason']} |")
    else:
        markdown.append("None.")
    markdown.append("")
    (output_dir / "summary.md").write_text("\n".join(markdown), encoding="utf-8")


def category_totals(lines: list[dict]) -> dict[str, str]:
    totals = {name: Decimal("0.00") for name in ("food", "snacks", "drinks", "household", "other")}
    for line in lines:
        category = line.get("category", "other")
        if category not in totals:
            category = "other"
        totals[category] += Decimal(str(line["line_total"]))
    return {name: f"{amount:.2f}" for name, amount in totals.items()}


def _fill_sheet(sheet, rows: list[dict], columns: tuple[str, ...], review_key: str = "") -> None:
    sheet.append(list(columns))
    for cell in sheet[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="left")
    for row in rows:
        sheet.append([row.get(column, "") for column in columns])
        if review_key and row.get(review_key) in (True, "yes", "true"):
            for cell in sheet[sheet.max_row]:
                cell.fill = REVIEW_FILL
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for index, column in enumerate(columns, start=1):
        width = max(len(column), *(len(str(row.get(column, ""))) for row in rows), 8)
        sheet.column_dimensions[get_column_letter(index)].width = min(width + 2, 42)
