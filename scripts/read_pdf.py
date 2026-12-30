"""Read selectable text from a batch PDF.

Story: the runner needs the printed lines, or an empty page when there is no text.
Steps:
1. Reject a file that is not a PDF.
2. Read text with pypdf when it is installed.
3. Fall back to a stream scan for the PDFs this repo writes.
"""

from __future__ import annotations

import re
from pathlib import Path

STREAM_TEXT = re.compile(rb"\((?:\\.|[^\\)])*\)\s*Tj")
PDF_STRING = re.compile(rb"\((?:\\.|[^\\)])*\)")


def pdf_unescape(raw: bytes) -> str:
    text = raw[1:-1].decode("latin-1")
    out: list[str] = []
    index = 0
    while index < len(text):
        char = text[index]
        if char == "\\" and index + 1 < len(text):
            out.append(text[index + 1])
            index += 2
            continue
        out.append(char)
        index += 1
    return "".join(out)


def extract_pdf_text(path: Path) -> str:
    """Return selectable text, or an empty string when the page has none."""
    data = path.read_bytes()
    if not data.startswith(b"%PDF"):
        raise ValueError(f"{path.name} is not a PDF")
    text = _extract_with_pypdf(path)
    if text.strip():
        return text
    return _extract_from_streams(data)


def _extract_with_pypdf(path: Path) -> str:
    try:
        from pypdf import PdfReader
    except ImportError:
        return ""
    reader = PdfReader(str(path))
    pages = [(page.extract_text() or "") for page in reader.pages]
    return "\n".join(pages)


def _extract_from_streams(data: bytes) -> str:
    lines: list[str] = []
    for match in STREAM_TEXT.finditer(data):
        raw = PDF_STRING.search(match.group(0))
        if raw is None:
            continue
        lines.append(pdf_unescape(raw.group(0)))
    return "\n".join(lines)
