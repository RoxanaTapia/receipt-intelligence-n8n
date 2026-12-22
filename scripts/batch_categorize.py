"""Assign one spending category per line from docs/categorization-schema.md."""

from __future__ import annotations

CATEGORIES = ("food", "snacks", "drinks", "household", "other")

# Longer phrases first so a later shorter token does not steal the match.
RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("other", ("pfand", "gift card", "deposit", "leergut")),
    (
        "snacks",
        ("chips", "schokolade", "chocolate", "kekse", "cookie", "gummibaerchen", "muesliriegel"),
    ),
    ("drinks", ("saft", "juice", "cola", "wasser", "water", "kaffee", "coffee", "tee", "tea")),
    (
        "household",
        (
            "spuelmittel",
            "spulmittel",
            "waschmittel",
            "kuechenrolle",
            "kuchenrolle",
            "shampoo",
            "seife",
            "soap",
            "detergent",
        ),
    ),
    (
        "food",
        (
            "tomaten",
            "tomato",
            "brot",
            "bread",
            "milch",
            "milk",
            "joghurt",
            "yogurt",
            "nudeln",
            "pasta",
            "kaese",
            "kase",
            "cheese",
            "haehnchen",
            "hahnchen",
            "chicken",
            "pute",
        ),
    ),
)


def categorize_item(description: str) -> str:
    """Return one allowed category. Unknown labels stay other."""
    text = _normalize(description)
    if not text:
        return "other"
    for category, tokens in RULES:
        if any(token in text for token in tokens):
            return category
    return "other"


def categorize_lines(lines: list[dict]) -> list[dict]:
    categorized = []
    for line in lines:
        item = dict(line)
        item["category"] = categorize_item(str(line.get("description", "")))
        categorized.append(item)
    return categorized


def _normalize(description: str) -> str:
    table = str.maketrans(
        {
            "ä": "ae",
            "ö": "oe",
            "ü": "ue",
            "ß": "ss",
            "Ä": "ae",
            "Ö": "oe",
            "Ü": "ue",
        }
    )
    return description.translate(table).lower()
