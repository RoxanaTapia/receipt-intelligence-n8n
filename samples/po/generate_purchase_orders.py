"""Generate three fictional purchase-order PDFs and their answer key.

Story: one run rewrites the three sample PDFs and the answer-key note together.
Steps:
1. Build and check the three orders.
2. Draw each PDF.
3. Write samples/po/README.md.

The real steps live in orders.py, draw_orders.py, and write_key.py.

The PDFs are digital text (not scans). Page streams are left uncompressed so
the sample banner and field values stay ordinary selectable text.

Requires reportlab:

    pip install reportlab
    python samples/po/generate_purchase_orders.py
"""

from __future__ import annotations

from pathlib import Path

from draw_orders import DRAWERS
from orders import build_orders
from write_key import render_readme

OUT_DIR = Path(__file__).resolve().parent


def main() -> None:
    # Step 1: build and check the three orders.
    orders = build_orders()
    for order in orders:
        destination = OUT_DIR / order["file"]
        # Step 2: draw each PDF.
        DRAWERS[order["layout"]](destination, order)
        print(
            f"{order['file']}: {order['pages']} page(s), "
            f"total {order['order_total']['value']} {order['currency']['value']}"
        )
    # Step 3: write the answer key.
    readme = OUT_DIR / "README.md"
    readme.write_text(render_readme(orders), encoding="utf-8")
    print(f"wrote {readme.name}")


if __name__ == "__main__":
    main()
