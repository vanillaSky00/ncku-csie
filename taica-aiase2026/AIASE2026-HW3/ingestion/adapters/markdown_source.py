from __future__ import annotations
from pathlib import Path
from ingestion.source_interface import SourceProtocol, RawDocument


class MarkdownSource:
    """
    Reads local .md and .txt files.
    No vendor dependencies — pure stdlib.
    """
    _EXTENSIONS = {".md", ".txt", ".rst"}

    @property
    def name(self) -> str:
        return "markdown"

    def can_handle(self, locator: str) -> bool:
        p = Path(locator)
        return p.suffix.lower() in self._EXTENSIONS and p.exists()

    def fetch(self, locator: str) -> list[RawDocument]:
        path    = Path(locator)
        content = path.read_text(encoding="utf-8", errors="replace").strip()
        # First line as title if it starts with #
        lines = content.splitlines()
        title = lines[0].lstrip("#").strip() if lines and lines[0].startswith("#") else path.stem
        return [RawDocument(
            content  = content,
            source   = str(path.resolve()),
            doc_type = "markdown",
            title    = title,
            meta     = {"filename": path.name, "size_bytes": path.stat().st_size},
        )]

    def health_check(self) -> bool:
        return True   # pure stdlib, always available