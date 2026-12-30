"""Public docs stay linked, and they stay free of provider names."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
README = ROOT / "README.md"
STANDARDS = DOCS / "n8n-workflow-standards.md"
OLD_STANDARDS = DOCS / "n8n-claude-standards.md"

LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
HTML_SRC = re.compile(r"""(?:src|href)=["']([^"']+)["']""", re.I)
PROVIDER = re.compile(
    r"\b(claude|anthropic|openai|chatgpt|gemini|sonnet|haiku|opus)\b"
    r"|gpt-"
    r"|n8n-claude",
    re.I,
)

PUBLIC_TEXT = [
    README,
    ROOT / "AGENTS.md",
    ROOT / ".env.example",
    ROOT / "deploy" / "docker-compose.yml",
    ROOT / "data" / "README.md",
    ROOT / "samples" / "README.md",
    *sorted(DOCS.glob("*.md")),
]


def _public_markdown() -> list[Path]:
    return [README, *sorted(DOCS.glob("*.md"))]


def _local_target(raw: str) -> str | None:
    target = raw.strip()
    if not target or target.startswith(("#", "mailto:", "http://", "https://")):
        return None
    return target.split("#", 1)[0]


class HandoffDocsTest(unittest.TestCase):
    def test_standards_doc_uses_provider_agnostic_name(self) -> None:
        self.assertTrue(STANDARDS.is_file(), "expected docs/n8n-workflow-standards.md")
        self.assertFalse(
            OLD_STANDARDS.exists(),
            "old provider-named standards file is still present",
        )
        for path in DOCS.iterdir():
            self.assertIsNone(
                PROVIDER.search(path.name),
                f"{path.name} still has a provider or model name",
            )

    def test_public_docs_have_no_provider_names(self) -> None:
        for path in PUBLIC_TEXT:
            with self.subTest(file=str(path.relative_to(ROOT))):
                text = path.read_text(encoding="utf-8")
                match = PROVIDER.search(text)
                found = match.group(0) if match else ""
                self.assertIsNone(
                    match,
                    f"{path.relative_to(ROOT)} still names a provider or model: {found}",
                )

    def test_relative_doc_links_resolve(self) -> None:
        for path in _public_markdown():
            text = path.read_text(encoding="utf-8")
            targets = LINK.findall(text) + HTML_SRC.findall(text)
            for raw in targets:
                local = _local_target(raw)
                if local is None:
                    continue
                resolved = (path.parent / local).resolve()
                with self.subTest(file=str(path.relative_to(ROOT)), link=raw):
                    self.assertTrue(
                        resolved.exists(),
                        f"{path.relative_to(ROOT)} links to missing path {raw}",
                    )

    def test_setup_docs_describe_self_hosted_handoff(self) -> None:
        setup = (DOCS / "n8n-setup.md").read_text(encoding="utf-8")
        readme = README.read_text(encoding="utf-8")
        env_example = (ROOT / ".env.example").read_text(encoding="utf-8")
        compose = (ROOT / "deploy" / "docker-compose.yml").read_text(encoding="utf-8")

        for text in (setup, readme, env_example, compose):
            self.assertIn("HOSTED_AI_API_KEY", text)

        self.assertIn("Docker", setup)
        self.assertIn("Hosted AI API key", setup)
        self.assertIn("Text-based PDFs", setup)
        self.assertIn("Hosted AI — Receipt Intelligence", setup)
        self.assertIn("text-based", readme.lower())
        self.assertNotIn("OCR", setup)
        self.assertIn("Scans and image-only files are out of scope.", setup)


if __name__ == "__main__":
    unittest.main()
