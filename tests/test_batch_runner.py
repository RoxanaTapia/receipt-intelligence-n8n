"""End-to-end proof for 25-PDF and 100-PDF batch delivery.

Story: a local runner must finish both client batch sizes, export CSV and
Excel, and flag printed totals that do not match the line items.
"""

from __future__ import annotations

import csv
import json
import sys
from decimal import Decimal
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from batch_catalog import mismatch_indexes  # noqa: E402
from generate_batch_pdfs import generate_batch  # noqa: E402
from pdf_text import write_blank_pdf  # noqa: E402
from run_batch import run_batch  # noqa: E402

CATEGORIES = {"food", "snacks", "drinks", "household", "other"}


def test_twenty_five_pdf_batch(tmp_path: Path) -> None:
    _assert_batch(tmp_path, 25, max_seconds=20)


def test_one_hundred_pdf_batch(tmp_path: Path) -> None:
    _assert_batch(tmp_path, 100, max_seconds=45)


def test_empty_and_non_text_pdfs_are_flagged(tmp_path: Path) -> None:
    source = tmp_path / "in"
    output = tmp_path / "out"
    source.mkdir()
    (source / "empty.pdf").write_bytes(b"")
    write_blank_pdf(source / "blank.pdf")
    (source / "notes.txt").write_text("ignore me", encoding="utf-8")

    summary = run_batch(source, output)

    assert summary["pdf_count"] == 2
    assert summary["skipped"] == 2
    assert summary["flagged"] == 2
    assert summary["processed"] == 0
    reasons = {item["file"]: item["reason"] for item in summary["flagged_items"]}
    assert "empty" in reasons["empty.pdf"]
    assert "text" in reasons["blank.pdf"]
    rows = list(csv.DictReader((output / "receipts.csv").open(encoding="utf-8")))
    assert len(rows) == 2
    assert all(row["needs_review"] == "yes" for row in rows)


def _assert_batch(tmp_path: Path, count: int, max_seconds: float) -> None:
    source = tmp_path / f"batch-{count}"
    output = tmp_path / f"out-{count}"
    documents = generate_batch(count, source)
    key = json.loads((source / "answer_key.json").read_text(encoding="utf-8"))

    summary = run_batch(source, output)

    assert summary["pdf_count"] == count
    assert summary["processed"] == count
    assert summary["skipped"] == 0
    assert summary["elapsed_seconds"] < max_seconds
    assert summary["flagged"] == len(mismatch_indexes(count))
    flagged_files = {item["file"] for item in summary["flagged_items"]}
    expected_flagged = {doc["file"] for doc in documents if doc["mismatch"]}
    assert flagged_files == expected_flagged
    for item in summary["flagged_items"]:
        assert "printed total does not match" in item["reason"]

    receipt_rows = list(csv.DictReader((output / "receipts.csv").open(encoding="utf-8")))
    line_rows = list(csv.DictReader((output / "line_items.csv").open(encoding="utf-8")))
    assert len(receipt_rows) == count
    assert len(line_rows) == summary["line_item_count"]
    assert len(line_rows) == sum(len(doc["line_items"]) for doc in documents)

    by_file = {doc["file"]: doc for doc in key["documents"]}
    for row in receipt_rows:
        expected = by_file[row["file"]]
        assert row["vendor"] == expected["vendor"]
        assert row["date"] == expected["date"]
        assert row["currency"] == expected["currency"]
        assert row["printed_total"] == expected["printed_total"]
        assert row["line_sum"] == expected["line_sum"]
        if expected["mismatch"]:
            assert row["needs_review"] == "yes"
            assert Decimal(row["printed_total"]) != Decimal(row["line_sum"])
        else:
            assert row["needs_review"] == "no"
            assert row["printed_total"] == row["line_sum"]

    seen_categories = set()
    for row in line_rows:
        expected = by_file[row["file"]]
        match = next(
            line for line in expected["line_items"] if line["description"] == row["description"]
        )
        assert row["category"] == match["category"]
        assert row["category"] in CATEGORIES
        assert row["line_total"] == match["line_total"]
        seen_categories.add(row["category"])
    assert seen_categories == CATEGORIES

    workbook = load_workbook(output / "receipts.xlsx")
    assert workbook.sheetnames == ["receipts", "line_items"]
    excel_receipts = list(workbook["receipts"].iter_rows(values_only=True))
    excel_lines = list(workbook["line_items"].iter_rows(values_only=True))
    assert len(excel_receipts) == count + 1
    assert len(excel_lines) == len(line_rows) + 1
    assert excel_receipts[0][0] == "file"
    assert excel_lines[0][8] == "category"

    saved = json.loads((output / "summary.json").read_text(encoding="utf-8"))
    assert saved["pdf_count"] == count
    assert saved["flagged"] == summary["flagged"]
    assert set(saved["totals_by_category"]) == CATEGORIES
    assert (output / "summary.md").is_file()
    category_sum = sum(Decimal(amount) for amount in saved["totals_by_category"].values())
    line_sum = sum(Decimal(row["line_total"]) for row in line_rows)
    assert category_sum == line_sum
