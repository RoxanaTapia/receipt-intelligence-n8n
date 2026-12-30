"""Write the purchase-order answer key in samples/po/README.md.

Story: the note lists every printed field and the page it is on.
Steps:
1. Write the file table and the field tables.
2. Write the line tables.
3. Add the JSON block the test reads.
"""

from __future__ import annotations

import json

from orders import BANNER


def pages_label(pages: list[int]) -> str:
    return ", ".join(str(page) for page in pages)


def table_row(*cells: object) -> str:
    return "| " + " | ".join(str(cell) for cell in cells) + " |"


def party_rows(prefix: str, party_fields: dict) -> list[str]:
    pages = pages_label(party_fields["pages"])
    return [
        table_row(f"{prefix} label", party_fields["label"], pages),
        table_row(f"{prefix} name", party_fields["name"], pages),
        table_row(f"{prefix} address", party_fields["address"], pages),
        table_row(f"{prefix} email", party_fields["email"], pages),
    ]


def render_readme(orders: list[dict]) -> str:
    lines: list[str] = [
        "# Sample purchase orders",
        "",
        "Three fictional purchase-order PDFs for later extraction scoring.",
        'Every page is marked "SAMPLE, fictional purchase order".',
        "Vendors, buyers, addresses, and amounts are made up.",
        "Mail uses example.com. There are no phone numbers.",
        "These files are not receipt samples, and they are not on the ingest allowlist.",
        "",
        "This note is the answer key.",
        "Each value is listed with the page it is printed on.",
        "A line total is quantity times unit price. The order total is the sum of the line totals.",
        (
            "The banner, the page count, and the line that says lines continue "
            "are page chrome, not order fields."
        ),
        "",
        "Regenerate the PDFs and this note from the repo root:",
        "",
        "```bash",
        "pip install reportlab",
        "python samples/po/generate_purchase_orders.py",
        "```",
        "",
        "The JSON block at the end is the same key. `tests/samples/test_po_samples.py` reads it.",
        "",
        "## Files",
        "",
        "| File | Layout | Pages |",
        "| --- | --- | --- |",
    ]
    for order in orders:
        lines.append(
            table_row(f"[{order['file']}]({order['file']})", order["summary"], order["pages"])
        )

    for order in orders:
        lines.extend(
            [
                "",
                f"## {order['file']}",
                "",
                order["summary"],
                "",
                "### Fields",
                "",
                "| Field | Value | Pages |",
                "| --- | --- | --- |",
                table_row(
                    "PO number",
                    order["po_number"]["value"],
                    pages_label(order["po_number"]["pages"]),
                ),
                table_row(
                    "Order date",
                    order["order_date"]["value"],
                    pages_label(order["order_date"]["pages"]),
                ),
            ]
        )
        lines.extend(party_rows("Vendor", order["vendor"]))
        lines.extend(party_rows("Buyer", order["buyer"]))
        if "ship_to" in order:
            lines.extend(party_rows("Ship-to", order["ship_to"]))
        lines.append(
            table_row(
                "Currency", order["currency"]["value"], pages_label(order["currency"]["pages"])
            )
        )
        lines.append(
            table_row(
                "Order total",
                order["order_total"]["value"],
                pages_label(order["order_total"]["pages"]),
            )
        )
        lines.extend(
            [
                "",
                "### Lines",
                "",
                "| Page | SKU | Description | Quantity | Unit price | Line total |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
        )
        for line in order["lines"]:
            lines.append(
                table_row(
                    line["page"],
                    line["sku"],
                    line["description"],
                    line["quantity"],
                    line["unit_price"],
                    line["line_total"],
                )
            )

    payload = {"banner": BANNER, "orders": orders}
    lines.extend(
        [
            "",
            "## Answer key",
            "",
            "Machine-readable copy of the tables above. The test reads this block.",
            "",
            "```json",
            json.dumps(payload, indent=2),
            "```",
            "",
        ]
    )
    return "\n".join(lines)
