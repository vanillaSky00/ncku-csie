from __future__ import annotations
import re
from pathlib import Path
from ingestion.source_interface import SourceProtocol, RawDocument


class ArxivSource:
    """
    Fetches paper text + metadata from arXiv.
    Accepts: full URL or bare ID (2310.11511).
    Only file that imports arxiv + pypdf.
    """
    _ID_PATTERN = re.compile(r"(\d{4}\.\d{4,5})(v\d+)?")

    def __init__(self, pdf_cache_dir: str = "data/raw"):
        self._cache = Path(pdf_cache_dir)
        self._cache.mkdir(parents=True, exist_ok=True)

    @property
    def name(self) -> str:
        return "arxiv"

    def can_handle(self, locator: str) -> bool:
        return "arxiv.org" in locator or bool(self._ID_PATTERN.search(locator))

    def fetch(self, locator: str) -> list[RawDocument]:
        try:
            import arxiv
            from pypdf import PdfReader
        except ImportError:
            raise RuntimeError("pip install arxiv pypdf")

        arxiv_id = self._extract_id(locator)
        if not arxiv_id:
            raise ValueError(f"Cannot extract arXiv ID from: {locator!r}")

        # Fetch metadata
        client = arxiv.Client()
        results = list(client.results(arxiv.Search(id_list=[arxiv_id])))
        if not results:
            raise ValueError(f"arXiv paper not found: {arxiv_id}")
        paper = results[0]

        # Download PDF (skip if cached)
        pdf_path = self._cache / f"{arxiv_id}.pdf"
        if not pdf_path.exists():
            paper.download_pdf(dirpath=str(self._cache), filename=f"{arxiv_id}.pdf")

        # Extract text
        reader   = PdfReader(str(pdf_path))
        pdf_text = "\n".join(
            page.extract_text() or "" for page in reader.pages
        ).strip()

        return [RawDocument(
            content  = pdf_text,
            source   = f"https://arxiv.org/abs/{arxiv_id}",
            doc_type = "arxiv",
            title    = paper.title,
            authors  = [a.name for a in paper.authors],
            abstract = paper.summary,
            meta     = {
                "arxiv_id":  arxiv_id,
                "published": str(paper.published),
                "doi":       paper.doi or "",
                "categories": paper.categories,
            },
        )]

    def health_check(self) -> bool:
        try:
            import arxiv  # noqa
            return True
        except ImportError:
            return False

    def _extract_id(self, locator: str) -> str | None:
        m = self._ID_PATTERN.search(locator)
        return m.group(1) if m else None