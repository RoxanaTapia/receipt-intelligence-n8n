"""Generate a deterministic 25-PDF or 100-PDF batch of text receipts.

Story: tests and a local delivery dry-run need the same PDFs every time.
Steps:
1. Read the batch size and output folder from the command line.
2. Write the PDFs and the answer key.
3. Print how many files were written.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from write_batch import generate_batch  # noqa: E402

# The real steps live in write_batch.py.


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a 25-PDF or 100-PDF text batch.")
    parser.add_argument("--count", type=int, choices=(25, 100), required=True)
    parser.add_argument("--out", type=Path, required=True, help="Directory for the PDFs")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    # Step 2: write the PDFs and the answer key.
    documents = generate_batch(args.count, args.out)
    mismatches = sum(1 for document in documents if document["mismatch"])
    print(f"wrote {len(documents)} PDFs to {args.out} ({mismatches} total mismatches)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
