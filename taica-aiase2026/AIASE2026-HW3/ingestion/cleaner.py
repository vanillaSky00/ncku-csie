"""
Normalizes raw text before chunking.
Pure functions — no vendor dependencies, easy to test.
"""
from __future__ import annotations
import re
from ingestion.source_interface import RawDocument
from pathlib import Path


def clean(doc: RawDocument) -> RawDocument:
    """Apply all cleaning steps and save processed text to data/processed/."""
    text = doc.content
    text = _remove_surrogates(text)
    text = _remove_null_bytes(text)
    text = _normalize_whitespace(text)
    text = _remove_repeated_newlines(text)
    text = _strip_page_headers_footers(text)
    text = text.strip()

    # Write to data/processed/ — decouples cleaning from embedding
    _save_processed(doc.source, text)

    from dataclasses import replace
    return replace(doc, content=text)


def _remove_surrogates(text: str) -> str:
    # pypdf sometimes produces lone UTF-16 surrogate chars (e.g. \ud835 for math fonts)
    # which are invalid in UTF-8. Encode with 'ignore' to silently drop them.
    return text.encode("utf-8", errors="ignore").decode("utf-8")

def _remove_null_bytes(text: str) -> str:
    return text.replace("\x00", "")

def _normalize_whitespace(text: str) -> str:
    # Replace tabs and non-breaking spaces with regular space
    return re.sub(r"[ \t\xa0]+", " ", text)

def _remove_repeated_newlines(text: str) -> str:
    return re.sub(r"\n{3,}", "\n\n", text)

def _strip_page_headers_footers(text: str) -> str:
    # Remove common PDF artifacts: page numbers, running headers
    text = re.sub(r"\n\s*\d+\s*\n", "\n", text)           # lone page numbers
    text = re.sub(r"^.{0,80}\d+\s*$", "", text, flags=re.MULTILINE)  # trailing numbers
    return text

def _save_processed(source: str, text: str) -> None:
    """Save cleaned text to data/processed/ for inspection and reruns."""
    proc_dir = Path("data/processed")
    proc_dir.mkdir(parents=True, exist_ok=True)
    # Derive filename from source
    safe_name = re.sub(r"[^a-zA-Z0-9_\-]", "_", source.split("/")[-1])[:80]
    if not safe_name.endswith(".txt"):
        safe_name += ".txt"
    (proc_dir / safe_name).write_text(text, encoding="utf-8")