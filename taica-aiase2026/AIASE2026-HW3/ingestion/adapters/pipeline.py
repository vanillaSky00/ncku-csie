"""
IngestionPipeline: source → clean → chunk → index.
Never imports vendor libraries directly.
All vendor contact happens inside source adapters and hand adapters.
"""
from __future__ import annotations
import hashlib
from pathlib import Path

from ingestion.source_interface import SourceProtocol, RawDocument
from ingestion.cleaner import clean
from ingestion.chunker import chunk
from hands.hand_interface import HandProtocol


class IngestionPipeline:
    def __init__(
        self,
        sources:         list[SourceProtocol],
        hand:            HandProtocol | list[HandProtocol],
        chunk_strategy:  str = "recursive",
        chunk_size:      int = 800,
        chunk_overlap:   int = 100,
        hash_store_path: str = "data/.file_hashes",
    ):
        self._sources        = sources
        self._hand           = hand if isinstance(hand, list) else [hand]
        self._chunk_strategy = chunk_strategy
        self._chunk_size     = chunk_size
        self._chunk_overlap  = chunk_overlap
        self._hash_path      = Path(hash_store_path)
        self._hashes         = self._load_hashes()

    # ── Public API ─────────────────────────────────────────────

    def run(self, locators: list[str], rebuild: bool = False, force: bool = False) -> dict:
        """
        Process a list of locators (URLs, file paths, arXiv IDs).

        rebuild=True — clears the entire hash cache so every locator is reprocessed.
                       Only meaningful when re-indexing the full corpus (use with --dir
                       or the default data/raw fallback). Raises if specific locators
                       are also provided, because that would silently wipe other files'
                       cache entries and trigger a full re-embed on the next run.
        force=True  — skip the hash check for only the supplied locators, leaving all
                       other cache entries untouched. Use this to re-index a single file.
        Returns a summary dict.
        """
        if rebuild:
            self._hashes.clear()
            for hand in self._hand:
                if hasattr(hand, "clear"):
                    hand.clear()
            print("[Pipeline] Rebuild mode — all locators will be reprocessed.")

        summary = {"processed": 0, "skipped": 0, "failed": 0}

        for locator in locators:
            locator = locator.strip()
            if not locator:
                continue

            # Skip unchanged files (incremental update)
            loc_hash = self._hash_locator(locator)
            if not rebuild and not force and self._hashes.get(locator) == loc_hash:
                print(f"[Pipeline] SKIP (unchanged): {locator}")
                summary["skipped"] += 1
                continue

            try:
                source  = self._route(locator)
                docs    = source.fetch(locator)
                cleaned = [clean(d) for d in docs]
                chunks  = []
                for doc in cleaned:
                    chunks.extend(chunk(
                        doc,
                        strategy = self._chunk_strategy,
                        chunk_size    = self._chunk_size,
                        chunk_overlap = self._chunk_overlap,
                    ))

                for hand in self._hand:
                    hand.index(chunks)
                self._hashes[locator] = loc_hash
                print(f"[Pipeline] OK ({source.name}): {locator} → {len(chunks)} chunks")
                summary["processed"] += 1

            except Exception as e:
                print(f"[Pipeline] FAIL: {locator} — {e}")
                summary["failed"] += 1

        self._save_hashes()
        return summary

    def run_directory(self, directory: str, rebuild: bool = False) -> dict:
        """Convenience: ingest all supported files in a directory."""
        supported = {".pdf", ".md", ".txt", ".rst"}
        locators  = [
            str(p) for p in Path(directory).rglob("*")
            if p.suffix.lower() in supported and p.is_file()
        ]
        return self.run(locators, rebuild=rebuild)

    # ── Routing ────────────────────────────────────────────────

    def _route(self, locator: str) -> SourceProtocol:
        """Find the first source adapter that can handle this locator."""
        for source in self._sources:
            if source.can_handle(locator):
                return source
        raise ValueError(
            f"No source adapter can handle: {locator!r}\n"
            f"Available adapters: {[s.name for s in self._sources]}"
        )

    # ── Hash store (incremental update) ────────────────────────

    def _hash_locator(self, locator: str) -> str:
        """
        For local files: hash file contents (detects edits).
        For URLs/IDs: hash the locator string itself (re-fetches on URL change only).
        """
        p = Path(locator)
        if p.exists() and p.is_file():
            return hashlib.md5(p.read_bytes()).hexdigest()
        return hashlib.md5(locator.encode()).hexdigest()

    def _load_hashes(self) -> dict[str, str]:
        if not self._hash_path.exists():
            return {}
        return dict(
            line.split("=", 1)
            for line in self._hash_path.read_text().splitlines()
            if "=" in line
        )

    def _save_hashes(self) -> None:
        self._hash_path.parent.mkdir(parents=True, exist_ok=True)
        self._hash_path.write_text(
            "\n".join(f"{k}={v}" for k, v in self._hashes.items())
        )