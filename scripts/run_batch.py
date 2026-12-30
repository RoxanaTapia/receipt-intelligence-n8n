"""Run a folder of text PDFs through extract, categorize, verify, and export.

Story: a delivery batch of receipts becomes CSV, Excel, and a summary.
Steps:
1. Read the input and output folders from the command line.
2. Run the folder.
3. Print how many PDFs were processed and flagged.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from run_folder import run_batch  # noqa: E402

# The real steps live in run_folder.py and process_pdf.py.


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
    # Step 2: run the folder.
    summary = run_batch(args.input, args.output)
    print(
        f"processed {summary['processed']} of {summary['pdf_count']} PDFs, "
        f"{summary['flagged']} flagged, {summary['elapsed_seconds']}s"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
