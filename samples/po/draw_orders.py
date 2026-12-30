"""Draw each purchase-order layout onto its sample PDF.

Story: the three fixtures use three page layouts, and each layout has its own drawer.
Steps:
1. Open the PDF for that order.
2. Draw the header, parties, and lines for the layout.
3. Save the page with the same banner and footer as the other samples.
"""

from __future__ import annotations

from pathlib import Path

from draw_page import (
    CONTENT_WIDTH,
    begin_page,
    draw_continuation,
    draw_meta_stack,
    draw_order_total,
    draw_table,
    draw_title,
    lines_on,
    meta_card,
    new_canvas,
    party_block,
    party_lines,
)


def draw_simple_table(path: Path, order: dict) -> None:
    pdf = new_canvas(path)
    sheet = begin_page(pdf, 1, 1)
    draw_title(sheet)
    draw_meta_stack(sheet, order)
    for party in (order["vendor"], order["buyer"]):
        sheet.y = party_block(sheet.pdf, sheet.margin, sheet.y, CONTENT_WIDTH, party) - 12
    draw_table(sheet, lines_on(order, 1))
    draw_order_total(sheet, order)
    sheet.draw_footer(continued=False)
    pdf.save()


def draw_bill_ship_columns(path: Path, order: dict) -> None:
    pdf = new_canvas(path)
    sheet = begin_page(pdf, 1, 1)
    draw_title(sheet)
    gap = 16
    col_w = (CONTENT_WIDTH - gap) / 2
    top = sheet.y
    vendor_bottom = party_block(sheet.pdf, sheet.margin, top, col_w, order["vendor"])
    meta_bottom = meta_card(sheet.pdf, sheet.margin + col_w + gap, top, col_w, order)
    sheet.y = min(vendor_bottom, meta_bottom) - 12
    bill_bottom = party_block(sheet.pdf, sheet.margin, sheet.y, col_w, order["buyer"])
    ship_bottom = party_block(
        sheet.pdf,
        sheet.margin + col_w + gap,
        sheet.y,
        col_w,
        order["ship_to"],
    )
    sheet.y = min(bill_bottom, ship_bottom) - 14
    draw_table(sheet, lines_on(order, 1))
    draw_order_total(sheet, order)
    sheet.draw_footer(continued=False)
    pdf.save()


def draw_multipage(path: Path, order: dict) -> None:
    pdf = new_canvas(path)
    page_count = order["pages"]
    for page in range(1, page_count + 1):
        sheet = begin_page(pdf, page, page_count)
        if page == 1:
            draw_title(sheet)
            draw_meta_stack(sheet, order)
            party_lines(sheet, order["vendor"])
            party_lines(sheet, order["buyer"])
            sheet.y -= 4
        else:
            if page not in order["po_number"]["pages"]:
                raise ValueError("continuation page is missing the PO number")
            draw_continuation(sheet, order["po_number"]["value"])
        draw_table(sheet, lines_on(order, page))
        draw_order_total(sheet, order)
        sheet.draw_footer(continued=page < page_count)
    pdf.save()


DRAWERS = {
    "simple-table": draw_simple_table,
    "bill-ship-columns": draw_bill_ship_columns,
    "multipage": draw_multipage,
}
