"""Draw the shared pieces of a purchase-order page.

Story: every sample page uses the same banner, table, parties, and footer.
Steps:
1. Open an uncompressed letter page.
2. Draw the banner, then the fields for that layout.
3. Keep every string inside its box.
"""

from __future__ import annotations

from pathlib import Path

from orders import BANNER
from reportlab.lib.colors import Color, HexColor, black, white
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

BANNER_BG = HexColor("#243044")
MUTED = HexColor("#52606D")
RULE = HexColor("#D5DEE7")
PANEL = HexColor("#F6F8FA")
HEADER_BG = HexColor("#E6EDF4")
ZEBRA = HexColor("#F5F8FB")

MARGIN = 40
CONTENT_WIDTH = letter[0] - 2 * MARGIN
COLUMNS = (
    ("sku", "SKU", 78, "left"),
    ("description", "Description", 220, "left"),
    ("quantity", "Qty", 50, "right"),
    ("unit_price", "Unit price", 92, "right"),
    ("line_total", "Line total", 92, "right"),
)


class Sheet:
    """One page in progress. Origin is the bottom left, in points."""

    def __init__(self, pdf: canvas.Canvas, page: int, page_count: int) -> None:
        self.pdf = pdf
        self.page = page
        self.page_count = page_count
        self.width, self.height = letter
        self.margin = MARGIN
        self.bottom = 56
        self.y = self.height - 48

    def draw_banner(self) -> None:
        self.pdf.setFillColor(BANNER_BG)
        self.pdf.rect(0, self.height - 24, self.width, 24, fill=1, stroke=0)
        draw(
            self.pdf, self.width / 2, self.height - 16, BANNER, "Helvetica-Bold", 9, white, "center"
        )

    def draw_footer(self, continued: bool) -> None:
        if continued:
            draw(
                self.pdf,
                self.margin,
                34,
                "Lines continue on the next page.",
                "Helvetica",
                8,
                MUTED,
            )
        draw(
            self.pdf,
            self.width - self.margin,
            34,
            f"Page {self.page} of {self.page_count}",
            "Helvetica",
            8,
            MUTED,
            "right",
        )


def draw(
    pdf: canvas.Canvas,
    x: float,
    y: float,
    value: str,
    font: str,
    size: float,
    color: Color,
    align: str = "left",
) -> None:
    if value == "":
        raise ValueError("refusing to draw an empty field")
    pdf.setFillColor(color)
    pdf.setFont(font, size)
    if align == "left":
        pdf.drawString(x, y, value)
    elif align == "right":
        pdf.drawRightString(x, y, value)
    elif align == "center":
        pdf.drawCentredString(x, y, value)
    else:
        raise ValueError(align)


def require_fit(value: str, font: str, size: float, max_width: float) -> None:
    width = stringWidth(value, font, size)
    if width > max_width + 0.2:
        raise ValueError(f"{value!r} is {width:.1f}pt wide and the space is {max_width:.1f}pt")


def party_block(
    pdf: canvas.Canvas,
    x: float,
    top: float,
    width: float,
    party: dict,
) -> float:
    """Draw a labeled name, address, and email. Return the y under the box."""
    pad = 8
    inner = width - 2 * pad
    require_fit(party["label"], "Helvetica-Bold", 8, inner)
    require_fit(party["name"], "Helvetica-Bold", 11, inner)
    require_fit(party["address"], "Helvetica", 9, inner)
    require_fit(party["email"], "Helvetica", 9, inner)

    box_h = 72
    bottom = top - box_h
    pdf.setFillColor(PANEL)
    pdf.setStrokeColor(RULE)
    pdf.setLineWidth(0.6)
    pdf.roundRect(x, bottom, width, box_h, 3, fill=1, stroke=1)
    draw(pdf, x + pad, top - 16, party["label"], "Helvetica-Bold", 8, MUTED)
    draw(pdf, x + pad, top - 32, party["name"], "Helvetica-Bold", 11, black)
    draw(pdf, x + pad, top - 46, party["address"], "Helvetica", 9, black)
    draw(pdf, x + pad, top - 60, party["email"], "Helvetica", 9, black)
    return bottom


def party_lines(sheet: Sheet, party: dict) -> None:
    """Plain stacked party, used by the long order so it does not look like the cards."""
    inner = CONTENT_WIDTH
    require_fit(party["name"], "Helvetica-Bold", 11, inner)
    require_fit(party["address"], "Helvetica", 9, inner)
    require_fit(party["email"], "Helvetica", 9, inner)
    draw(sheet.pdf, sheet.margin, sheet.y, party["label"], "Helvetica-Bold", 8, MUTED)
    sheet.y -= 14
    draw(sheet.pdf, sheet.margin, sheet.y, party["name"], "Helvetica-Bold", 11, black)
    sheet.y -= 14
    draw(sheet.pdf, sheet.margin, sheet.y, party["address"], "Helvetica", 9, black)
    sheet.y -= 13
    draw(sheet.pdf, sheet.margin, sheet.y, party["email"], "Helvetica", 9, black)
    sheet.y -= 16


def draw_table(sheet: Sheet, lines: list[dict]) -> None:
    if not lines:
        raise ValueError(f"page {sheet.page} has no lines")
    pdf = sheet.pdf
    x = sheet.margin
    top = sheet.y
    width = sum(column[2] for column in COLUMNS)
    if abs(width - CONTENT_WIDTH) > 0.1:
        raise ValueError("table columns do not fill the page width")
    row_h = 18
    header_h = 18
    height = header_h + row_h * len(lines)
    bottom = top - height
    if bottom < sheet.bottom:
        raise ValueError(f"table overflows page {sheet.page}")

    pdf.setFillColor(HEADER_BG)
    pdf.rect(x, top - header_h, width, header_h, fill=1, stroke=0)
    for index in range(len(lines)):
        if index % 2 == 1:
            row_top = top - header_h - index * row_h
            pdf.setFillColor(ZEBRA)
            pdf.rect(x, row_top - row_h, width, row_h, fill=1, stroke=0)

    def paint(
        value: str,
        left: float,
        col_w: float,
        baseline: float,
        align: str,
        font: str,
        size: float,
        color: Color,
    ) -> None:
        pad = 4
        require_fit(value, font, size, col_w - 2 * pad)
        if align == "left":
            draw(pdf, left + pad, baseline, value, font, size, color)
        else:
            draw(pdf, left + col_w - pad, baseline, value, font, size, color, "right")

    cursor = x
    for _key, label, col_w, align in COLUMNS:
        paint(label, cursor, col_w, top - 12, align, "Helvetica-Bold", 8, MUTED)
        cursor += col_w

    for index, line in enumerate(lines):
        baseline = top - header_h - index * row_h - 12
        values = {
            "sku": line["sku"],
            "description": line["description"],
            "quantity": str(line["quantity"]),
            "unit_price": line["unit_price"],
            "line_total": line["line_total"],
        }
        cursor = x
        for key, _label, col_w, align in COLUMNS:
            paint(values[key], cursor, col_w, baseline, align, "Helvetica", 9, black)
            cursor += col_w

    pdf.setStrokeColor(RULE)
    pdf.setLineWidth(0.4)
    pdf.rect(x, bottom, width, height, fill=0, stroke=1)
    pdf.line(x, top - header_h, x + width, top - header_h)
    cursor = x
    for _key, _label, col_w, _align in COLUMNS[:-1]:
        cursor += col_w
        pdf.line(cursor, bottom, cursor, top)
    for index in range(1, len(lines)):
        rule_y = top - header_h - index * row_h
        pdf.line(x, rule_y, x + width, rule_y)
    sheet.y = bottom - 16


def draw_order_total(sheet: Sheet, order: dict) -> None:
    if sheet.page not in order["order_total"]["pages"]:
        return
    if sheet.y < sheet.bottom + 28:
        raise ValueError(f"order total collides with the footer on page {sheet.page}")
    right = sheet.width - sheet.margin
    amount = order["order_total"]["value"]
    amount_w = stringWidth(amount, "Helvetica-Bold", 12)
    draw(sheet.pdf, right - amount_w - 12, sheet.y, "Order total", "Helvetica", 9, MUTED, "right")
    draw(sheet.pdf, right, sheet.y, amount, "Helvetica-Bold", 12, black, "right")
    if sheet.page in order["currency"]["pages"]:
        currency = order["currency"]["value"]
        currency_w = stringWidth(currency, "Helvetica-Bold", 10)
        draw(
            sheet.pdf,
            right - currency_w - 12,
            sheet.y - 16,
            "Currency",
            "Helvetica",
            9,
            MUTED,
            "right",
        )
        draw(sheet.pdf, right, sheet.y - 16, currency, "Helvetica-Bold", 10, black, "right")
    sheet.y -= 32


def draw_title(sheet: Sheet) -> None:
    draw(sheet.pdf, sheet.margin, sheet.y, "Purchase order", "Helvetica-Bold", 18, black)
    sheet.y -= 28


def draw_meta_stack(sheet: Sheet, order: dict) -> None:
    """PO number, date, and currency, one under another."""
    rows = (
        ("PO number", order["po_number"]),
        ("Order date", order["order_date"]),
        ("Currency", order["currency"]),
    )
    value_x = sheet.margin + 100
    max_width = sheet.width - sheet.margin - value_x
    for label, field in rows:
        if sheet.page not in field["pages"]:
            continue
        require_fit(field["value"], "Helvetica", 11, max_width)
        draw(sheet.pdf, sheet.margin, sheet.y, label, "Helvetica", 9, MUTED)
        draw(sheet.pdf, value_x, sheet.y, field["value"], "Helvetica", 11, black)
        sheet.y -= 18
    sheet.y -= 6


def draw_continuation(sheet: Sheet, po_number: str) -> None:
    draw(sheet.pdf, sheet.margin, sheet.y, "Purchase order", "Helvetica", 10, MUTED)
    x = sheet.margin + stringWidth("Purchase order", "Helvetica", 10) + 8
    draw(sheet.pdf, x, sheet.y, po_number, "Helvetica-Bold", 11, black)
    x += stringWidth(po_number, "Helvetica-Bold", 11) + 8
    draw(sheet.pdf, x, sheet.y, "continued", "Helvetica", 10, MUTED)
    sheet.y -= 22


def new_canvas(path: Path) -> canvas.Canvas:
    pdf = canvas.Canvas(
        str(path),
        pagesize=letter,
        pageCompression=0,
        invariant=1,
        lang="en-US",
    )
    pdf.setTitle("Fictional sample purchase order")
    pdf.setAuthor("Fictional sample")
    pdf.setCreator("samples/po/generate_purchase_orders.py")
    return pdf


def begin_page(pdf: canvas.Canvas, page: int, page_count: int) -> Sheet:
    if page > 1:
        pdf.showPage()
    sheet = Sheet(pdf, page, page_count)
    sheet.draw_banner()
    return sheet


def lines_on(order: dict, page: int) -> list[dict]:
    return [line for line in order["lines"] if line["page"] == page]


def meta_card(pdf: canvas.Canvas, x: float, top: float, width: float, order: dict) -> float:
    """Right-hand header card: PO number, date, and currency beside the vendor."""
    box_h = 72
    bottom = top - box_h
    pdf.setFillColor(PANEL)
    pdf.setStrokeColor(RULE)
    pdf.setLineWidth(0.6)
    pdf.roundRect(x, bottom, width, box_h, 3, fill=1, stroke=1)
    rows = (
        ("PO number", order["po_number"]["value"]),
        ("Order date", order["order_date"]["value"]),
        ("Currency", order["currency"]["value"]),
    )
    baseline = top - 20
    value_x = x + 78
    max_width = x + width - 8 - value_x
    for label, value in rows:
        require_fit(value, "Helvetica", 10, max_width)
        draw(pdf, x + 8, baseline, label, "Helvetica", 8, MUTED)
        draw(pdf, value_x, baseline, value, "Helvetica", 10, black)
        baseline -= 18
    return bottom
