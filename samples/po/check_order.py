"""Check one purchase-order fixture before it is drawn.

Story: the answer key and the pages must agree, or the generator stops.
Steps:
1. Check the layout and page list.
2. Check each party, including the example.com mail.
3. Check line arithmetic and the order total.
"""

from __future__ import annotations

from decimal import Decimal

MONEY = Decimal("0.01")
LAYOUTS = ("simple-table", "bill-ship-columns", "multipage")


def money(value: str) -> Decimal:
    """Parse a positive amount that already has two decimal places."""
    amount = Decimal(value)
    if amount.as_tuple().exponent != -2 or amount <= 0:
        raise ValueError(f"{value!r} must be a positive amount with two decimals")
    return amount


def check_pages(pages: list[int], page_count: int, label: str) -> None:
    if not pages or pages != sorted(pages) or len(pages) != len(set(pages)):
        raise ValueError(f"{label} pages must be a unique ascending list")
    if pages[0] < 1 or pages[-1] > page_count:
        raise ValueError(f"{label} falls outside the document")


def check_party(party: dict, page_count: int, label: str) -> None:
    for key in ("label", "name", "address", "email", "pages"):
        if key not in party:
            raise ValueError(f"{label} is missing {key}")
    if not party["email"].endswith("@example.com"):
        raise ValueError(f"{label} email must use example.com")
    check_pages(party["pages"], page_count, label)


def validate(order: dict) -> None:
    """Refuse a fixture whose key would disagree with what the pages draw."""
    page_count = order["pages"]
    layout = order["layout"]
    if layout not in LAYOUTS:
        raise ValueError(layout)
    if layout == "simple-table" and (page_count != 1 or "ship_to" in order):
        raise ValueError("the simple table is one page and has no ship-to block")
    if layout == "bill-ship-columns" and (page_count != 1 or "ship_to" not in order):
        raise ValueError("the column layout needs one page and a ship-to block")
    if layout == "multipage":
        if page_count not in (2, 3):
            raise ValueError("the long order is 2 or 3 pages")
        if order["order_total"]["pages"] != [page_count]:
            raise ValueError("the order total belongs on the last page only")
        if order["po_number"]["pages"] != list(range(1, page_count + 1)):
            raise ValueError("the PO number is repeated on every page")

    if layout in ("simple-table", "bill-ship-columns"):
        for label in ("po_number", "order_date", "currency", "order_total"):
            if order[label]["pages"] != [1]:
                raise ValueError(f"{label} should be on page 1")
        for label in ("vendor", "buyer"):
            if order[label]["pages"] != [1]:
                raise ValueError(f"{label} should be on page 1")

    check_pages(order["po_number"]["pages"], page_count, "PO number")
    check_pages(order["order_date"]["pages"], page_count, "order date")
    check_pages(order["currency"]["pages"], page_count, "currency")
    check_pages(order["order_total"]["pages"], page_count, "order total")
    if order["currency"]["value"] not in {"USD", "EUR", "GBP"}:
        raise ValueError("currency must be USD, EUR, or GBP")
    for page in order["order_total"]["pages"]:
        if page not in order["currency"]["pages"]:
            raise ValueError("currency is printed beside the order total")

    check_party(order["vendor"], page_count, "vendor")
    check_party(order["buyer"], page_count, "buyer")
    if "ship_to" in order:
        check_party(order["ship_to"], page_count, "ship-to")
        if order["ship_to"]["label"] != "SHIP TO":
            raise ValueError("ship-to label must read SHIP TO")

    line_pages = [line["page"] for line in order["lines"]]
    if not line_pages or line_pages != sorted(line_pages):
        raise ValueError("lines should be grouped by page")
    if set(line_pages) != set(range(1, page_count + 1)):
        raise ValueError("every page should carry at least one line")
    skus = [line["sku"] for line in order["lines"]]
    if len(skus) != len(set(skus)):
        raise ValueError("duplicate SKU")

    total = Decimal("0.00")
    for line in order["lines"]:
        price = money(line["unit_price"])
        quantity = line["quantity"]
        if not isinstance(quantity, int) or quantity <= 0:
            raise ValueError(f"{line['sku']} quantity")
        expect = (price * quantity).quantize(MONEY)
        if Decimal(line["line_total"]) != expect:
            raise ValueError(f"{line['sku']} line total")
        if not 1 <= line["page"] <= page_count:
            raise ValueError(f"{line['sku']} page")
        total += expect
    if Decimal(order["order_total"]["value"]) != total:
        raise ValueError(
            f"{order['file']} total is {order['order_total']['value']}, lines sum to {total:.2f}"
        )
