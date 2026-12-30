"""Write a deterministic 25-PDF or 100-PDF batch of text receipts.

Story: tests and a local delivery dry-run need the same PDFs every time.
Steps:
1. Build the catalog for the requested count.
2. Draw each receipt or invoice as selectable text.
3. Write answer_key.json so a later check can see the intended totals.
"""

from __future__ import annotations

import json
from pathlib import Path

from batch_catalog import build_batch, mismatch_indexes, render_lines
from write_pdf import write_text_pdf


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
