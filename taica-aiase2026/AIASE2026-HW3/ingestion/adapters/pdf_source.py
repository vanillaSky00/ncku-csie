from __future__ import annotations
from pathlib import Path
from ingestion.source_interface import SourceProtocol, RawDocument


class PDFSource:
    """
    Extracts text from a local PDF file.
    Only file that imports pypdf / unstructured for PDFs.
    """
    def __init__(self, use_hi_res: bool = False):
        # hi_res = use unstructured (slower, better for scanned PDFs)
        # False  = use pypdf  (fast, good for native-text PDFs)
        self._hi_res = use_hi_res

    @property
    def name(self) -> str:
        return "pdf"

    def can_handle(self, locator: str) -> bool:
        return (
            Path(locator).suffix.lower() == ".pdf"
            and Path(locator).exists()
        )

    def fetch(self, locator: str) -> list[RawDocument]:
        path = Path(locator)
        content = self._hi_res_extract(path) if self._hi_res else self._fast_extract(path)
        return [RawDocument(
            content  = content,
            source   = str(path.resolve()),
            doc_type = "pdf",
            title    = path.stem,
            meta     = {"filename": path.name, "size_bytes": path.stat().st_size},
        )]

    def _fast_extract(self, path: Path) -> str:
        try:
            from pypdf import PdfReader
        except ImportError:
            raise RuntimeError("pip install pypdf")
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages).strip()

    def _hi_res_extract(self, path: Path) -> str:
        try:
            from unstructured.partition.auto import partition
        except ImportError:
            raise RuntimeError("pip install unstructured[pdf]")
        elements = partition(str(path), strategy="hi_res")
        return "\n\n".join(str(el) for el in elements if str(el).strip())

    def health_check(self) -> bool:
        try:
            from pypdf import PdfReader  # noqa
            return True
        except ImportError:
            return False