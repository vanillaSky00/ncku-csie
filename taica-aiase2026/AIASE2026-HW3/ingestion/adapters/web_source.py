from __future__ import annotations
from ingestion.source_interface import SourceProtocol, RawDocument


class WebSource:
    """
    Fetches and extracts clean text from any web URL.
    Only file that imports requests + trafilatura.
    trafilatura is purpose-built for main-content extraction
    (removes nav, ads, footers) — much better than raw BeautifulSoup.
    """
    def __init__(self, timeout: int = 15):
        self._timeout = timeout

    @property
    def name(self) -> str:
        return "web"

    def can_handle(self, locator: str) -> bool:
        return locator.startswith(("http://", "https://")) and "arxiv.org" not in locator

    def fetch(self, locator: str) -> list[RawDocument]:
        try:
            import requests
            import trafilatura
        except ImportError:
            raise RuntimeError("pip install requests trafilatura")

        # Try trafilatura's own downloader first (handles some anti-bot measures)
        downloaded = trafilatura.fetch_url(locator)
        if downloaded:
            html = downloaded
        else:
            resp = requests.get(locator, timeout=self._timeout, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                              "AppleWebKit/537.36 (KHTML, like Gecko) "
                              "Chrome/124.0.0.0 Safari/537.36"
            })
            resp.raise_for_status()
            html = resp.text

        # trafilatura extracts main article content, strips boilerplate
        content = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=True,
            no_fallback=False,
        ) or ""

        if not content.strip():
            raise ValueError(f"No extractable content at: {locator}")

        # Try to get title from HTML
        title = ""
        if "<title>" in html:
            import re
            m = re.search(r"<title>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
            title = m.group(1).strip() if m else ""

        return [RawDocument(
            content  = content.strip(),
            source   = locator,
            doc_type = "web",
            title    = title,
            meta     = {
                "url":         locator,
                "status_code": resp.status_code,
                "content_type": resp.headers.get("content-type", ""),
            },
        )]

    def health_check(self) -> bool:
        try:
            import requests       # noqa
            import trafilatura    # noqa
            return True
        except ImportError:
            return False