"""Generate a deterministic 25-PDF or 100-PDF batch of text receipts.

Story: tests and a local delivery dry-run need the same PDFs every time.
Steps:
1. Build the catalog for the requested count.
2. Draw each receipt or invoice as selectable text.
3. Write answer_key.json so a later check can see the intended totals.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from batch_catalog import build_batch, mismatch_indexes, render_lines  # noqa: E402
from pdf_text import write_text_pdf  # noqa: E402


def generate_batch(count: int, output_dir: Path) -> list[dict]:
    output_dir.mkdir(parents=True, exist_ok=True)
    documents = build_batch(count)
    for document in documents:
        write_text_pdf(
            output_dir / document["file"],
            render_lines(document),
            title=document["document_id"],
        )
    key = {
        "count": count,
        "mismatch_indexes": mismatch_indexes(count),
        "documents": documents,
    }
    (output_dir / "answer_key.json").write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8")
    return documents


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a 25-PDF or 100-PDF text batch.")
    parser.add_argument("--count", type=int, choices=(25, 100), required=True)
    parser.add_argument("--out", type=Path, required=True, help="Directory for the PDFs")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    documents = generate_batch(args.count, args.out)
    mismatches = sum(1 for document in documents if document["mismatch"])
    print(f"wrote {len(documents)} PDFs to {args.out} ({mismatches} total mismatches)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
