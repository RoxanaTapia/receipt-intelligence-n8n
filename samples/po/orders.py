"""Build the three fictional purchase orders and their line items.

Story: the sample PDFs and the answer key share one list of orders.
Steps:
1. Make each line from SKU, quantity, and unit price.
2. Attach vendor, buyer, and the printed fields.
3. Check each order before it is drawn.
"""

from __future__ import annotations

from decimal import Decimal

from check_order import MONEY, money, validate

BANNER = "SAMPLE, fictional purchase order"


def make_line(sku: str, description: str, quantity: int, unit_price: str, page: int) -> dict:
    price = money(unit_price)
    line_total = (price * quantity).quantize(MONEY)
    return {
        "sku": sku,
        "description": description,
        "quantity": quantity,
        "unit_price": f"{price:.2f}",
        "line_total": f"{line_total:.2f}",
        "page": page,
    }


def party(label: str, name: str, address: str, email: str, pages: list[int]) -> dict:
    return {
        "label": label,
        "name": name,
        "address": address,
        "email": email,
        "pages": pages,
    }


def build_orders() -> list[dict]:
    simple_lines = [
        make_line("HP-2201", "Uncoated copy paper, ream", 10, "6.40", 1),
        make_line("HP-1180", "Ballpoint pens, box of 12", 6, "4.25", 1),
        make_line("HP-3304", "Manila folders, pack of 25", 8, "7.15", 1),
        make_line("HP-0902", "Binder clips, assorted", 3, "5.90", 1),
    ]
    column_lines = [
        make_line("BK-014", "Stoneware mug, slate glaze", 24, "8.50", 1),
        make_line("BK-027", "Dinner plate, 10 inch", 24, "11.00", 1),
        make_line("BK-033", "Large serving bowl", 12, "16.75", 1),
        make_line("BK-041", "Sand linen napkin", 40, "3.20", 1),
        make_line("BK-052", "Teaspoon, brushed steel", 36, "2.45", 1),
    ]
    long_lines = [
        make_line("NR-1001", "Digital caliper, 150 mm", 5, "24.00", 1),
        make_line("NR-1002", "Steel ruler, 300 mm", 12, "3.50", 1),
        make_line("NR-1003", "Grid notebook, A4", 20, "4.80", 1),
        make_line("NR-1004", "Safety goggles", 15, "6.25", 1),
        make_line("NR-1005", "Nitrile gloves, box of 100", 10, "8.90", 1),
        make_line("NR-1006", "Isopropyl wipes, pack of 50", 18, "2.40", 1),
        make_line("NR-1007", "Cable ties, pack of 200", 7, "5.15", 1),
        make_line("NR-1008", "White label tape", 9, "11.30", 1),
        make_line("NR-1009", "LED bench lamp", 4, "32.50", 1),
        make_line("NR-1010", "Storage bin, 12 liter", 16, "4.75", 1),
        make_line("NR-1011", "Letter clipboard", 14, "2.85", 1),
        make_line("NR-1012", "Packing tape, 6 rolls", 8, "9.60", 1),
        make_line("NR-1013", "Black permanent marker", 30, "1.25", 2),
        make_line("NR-1014", "First aid refill kit", 3, "18.40", 2),
        make_line("NR-1015", "Extension cord, 5 meter", 6, "13.75", 2),
        make_line("NR-1016", "Large desk mat", 5, "21.00", 2),
        make_line("NR-1017", "Two-step stool", 2, "45.00", 2),
        make_line("NR-1018", "Silent wall clock", 6, "14.50", 2),
        make_line("NR-1019", "Waste bin, 20 liter", 8, "9.95", 2),
        make_line("NR-1020", "Hand soap, carton of 4", 4, "12.80", 2),
        make_line("NR-1021", "Paper towel, carton", 6, "15.20", 2),
        make_line("NR-1022", "Broom with dustpan", 4, "11.45", 2),
        make_line("NR-1023", "Doorstop wedge", 12, "2.15", 2),
        make_line("NR-1024", "Shelf label holder", 20, "1.85", 2),
        make_line("NR-1025", "Key cabinet, 20 hooks", 1, "36.00", 3),
        make_line("NR-1026", "Wet floor sign", 5, "8.70", 3),
        make_line("NR-1027", "Batteries, AA pack of 20", 9, "7.60", 3),
        make_line("NR-1028", "Utility knife", 6, "4.35", 3),
        make_line("NR-1029", "Clear storage box", 10, "3.90", 3),
        make_line("NR-1030", "Wall hook, pack of 6", 8, "5.55", 3),
    ]

    orders = [
        {
            "file": "01-simple-table.pdf",
            "layout": "simple-table",
            "summary": (
                "One-page table. Vendor and buyer are stacked above the lines. "
                "The total is on that page."
            ),
            "pages": 1,
            "po_number": {"value": "PO-1847", "pages": [1]},
            "order_date": {"value": "February 3, 2026", "pages": [1]},
            "vendor": party(
                "VENDOR",
                "Harbor and Pine Supply",
                "18 Cedar Lane, Mapleford, Exampleland",
                "sales@example.com",
                [1],
            ),
            "buyer": party(
                "BUYER",
                "Linden Reading Room",
                "4 North Dock Street, Cedarholm, Exampleland",
                "buying@example.com",
                [1],
            ),
            "currency": {"value": "USD", "pages": [1]},
            "lines": simple_lines,
            "order_total": {"value": _sum(simple_lines), "pages": [1]},
        },
        {
            "file": "02-bill-ship-columns.pdf",
            "layout": "bill-ship-columns",
            "summary": (
                "Two-column header. Bill to and ship to sit side by side. "
                "The total is on that page."
            ),
            "pages": 1,
            "po_number": {"value": "PO-2026-077", "pages": [1]},
            "order_date": {"value": "April 18, 2026", "pages": [1]},
            "vendor": party(
                "VENDOR",
                "Brightkiln Studio",
                "420 Kiln Road, Redclay, Exampleland",
                "studio@example.com",
                [1],
            ),
            "buyer": party(
                "BILL TO",
                "Paperwhistle Atelier",
                "88 Willow Court, West Larkspur, Exampleland",
                "accounts@example.com",
                [1],
            ),
            "ship_to": party(
                "SHIP TO",
                "Paperwhistle Atelier Warehouse",
                "15 Loading Dock Way, West Larkspur, Exampleland",
                "receiving@example.com",
                [1],
            ),
            "currency": {"value": "EUR", "pages": [1]},
            "lines": column_lines,
            "order_total": {"value": _sum(column_lines), "pages": [1]},
        },
        {
            "file": "03-multipage-lines.pdf",
            "layout": "multipage",
            "summary": (
                "Three pages. Lines continue past page 1. The total is on the last page only."
            ),
            "pages": 3,
            "po_number": {"value": "PO-55910", "pages": [1, 2, 3]},
            "order_date": {"value": "January 22, 2026", "pages": [1]},
            "vendor": party(
                "VENDOR",
                "North Wren Instruments",
                "90 Station Yard, Brindleford, Exampleland",
                "orders@example.com",
                [1],
            ),
            "buyer": party(
                "BILL TO",
                "Larkspur Schools Facilities",
                "2 Orchard Road, North Wren, Exampleland",
                "facilities@example.com",
                [1],
            ),
            "currency": {"value": "GBP", "pages": [1, 3]},
            "lines": long_lines,
            "order_total": {"value": _sum(long_lines), "pages": [3]},
        },
    ]
    for order in orders:
        validate(order)
    return orders


def _sum(lines: list[dict]) -> str:
    total = sum((Decimal(line["line_total"]) for line in lines), Decimal("0.00"))
    return f"{total:.2f}"
