"""Write and read simple text-based PDFs.

The writer emits uncompressed Helvetica pages so a batch fixture stays
selectable text. The reader uses pypdf when it is installed, and falls back
to a small stream scan for the PDFs this repo writes.
"""

from __future__ import annotations

import re
from pathlib import Path

PAGE_WIDTH = 612
PAGE_HEIGHT = 792
LEFT = 48
TOP = 744
LINE_HEIGHT = 14
FONT_SIZE = 11

STREAM_TEXT = re.compile(rb"\((?:\\.|[^\\)])*\)\s*Tj")
PDF_STRING = re.compile(rb"\((?:\\.|[^\\)])*\)")


def pdf_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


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


def write_text_pdf(path: Path, lines: list[str], title: str = "Sample document") -> None:
    """Write a one-page text PDF. Empty lines stay blank on the page."""
    if not lines:
        raise ValueError("refusing to write a PDF with no lines")
    content = _page_stream(lines)
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 "
            + f"{PAGE_WIDTH} {PAGE_HEIGHT}".encode("ascii")
            + b"] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>"
        ),
        b"<< /Length "
        + str(len(content)).encode("ascii")
        + b" >>\nstream\n"
        + content
        + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Title (" + pdf_escape(title).encode("latin-1") + b") /Producer (batch-pdf) >>",
    ]
    path.write_bytes(_assemble(objects))


def write_blank_pdf(path: Path) -> None:
    """Write a one-page PDF with no text operators."""
    content = b"0.8 0.8 0.8 RG 48 700 200 40 re S\n"
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Contents 4 0 R /Resources << >> >>"
        ),
        b"<< /Length "
        + str(len(content)).encode("ascii")
        + b" >>\nstream\n"
        + content
        + b"\nendstream",
    ]
    path.write_bytes(_assemble(objects))


def extract_pdf_text(path: Path) -> str:
    """Return selectable text, or an empty string when the page has none."""
    data = path.read_bytes()
    if not data.startswith(b"%PDF"):
        raise ValueError(f"{path.name} is not a PDF")
    text = _extract_with_pypdf(path)
    if text.strip():
        return text
    return _extract_from_streams(data)


def _page_stream(lines: list[str]) -> bytes:
    commands = ["BT", f"/F1 {FONT_SIZE} Tf", f"{LEFT} {TOP} Td"]
    for index, line in enumerate(lines):
        if index:
            commands.append(f"0 -{LINE_HEIGHT} Td")
        commands.append(f"({pdf_escape(line)}) Tj")
    commands.append("ET")
    return "\n".join(commands).encode("latin-1")


def _assemble(objects: list[bytes]) -> bytes:
    parts = [b"%PDF-1.4\n"]
    offsets = [0]
    cursor = len(parts[0])
    for number, body in enumerate(objects, start=1):
        offsets.append(cursor)
        chunk = f"{number} 0 obj\n".encode("ascii") + body + b"\nendobj\n"
        parts.append(chunk)
        cursor += len(chunk)
    xref_at = cursor
    xref = [f"xref\n0 {len(objects) + 1}\n", "0000000000 65535 f \n"]
    for offset in offsets[1:]:
        xref.append(f"{offset:010d} 00000 n \n")
    trailer = (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R /Info {len(objects)} 0 R >>\n"
        if len(objects) >= 6
        else f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
    )
    parts.append("".join(xref).encode("ascii"))
    parts.append(trailer.encode("ascii"))
    parts.append(f"startxref\n{xref_at}\n%%EOF\n".encode("ascii"))
    return b"".join(parts)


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
