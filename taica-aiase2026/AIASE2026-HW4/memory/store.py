"""Persistent JSON store for memory observations.

The store writes observations to disk, reloads them across process restarts,
and deduplicates records by id.
"""
from __future__ import annotations
import hashlib
import json
import os
import tempfile
import time


class JsonStore:
    def __init__(self, path: str):
        self.path = path
        self.items: list[dict] = []
        self.load()

    def load(self) -> None:
        """Load items from disk.

        Missing files, malformed JSON, and non-list payloads are treated as an
        empty store.
        """
        if not os.path.exists(self.path):
            self.items = []
            return

        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, json.JSONDecodeError):
            self.items = []
            return

        self.items = data if isinstance(data, list) else []

    def _persist(self) -> None:
        """Persist the current items to disk as formatted JSON."""
        directory = os.path.dirname(os.path.abspath(self.path))
        os.makedirs(directory, exist_ok=True)

        fd, tmp_path = tempfile.mkstemp(prefix=".pi-memory-", suffix=".json", dir=directory)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(self.items, f, ensure_ascii=False, indent=2)
                f.write("\n")
            os.replace(tmp_path, self.path)
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

    def add(self, obs: dict) -> bool:
        """Add one observation and return whether a new record was persisted."""
        item = self._prepare_item(obs)

        if any(existing.get("id") == item["id"] for existing in self.items):
            return False

        conflict_index = self._find_conflict_index(item)
        if conflict_index is not None:
            self._mark_conflict_update(item, self.items[conflict_index])
            self.items[conflict_index] = item
            self._persist()
            return True

        self.items.append(item)
        self._persist()
        return True

    def _prepare_item(self, obs: dict) -> dict:
        item = dict(obs)
        if not item.get("id") and isinstance(item.get("summary"), str):
            item["id"] = hashlib.sha256(item["summary"].encode("utf-8")).hexdigest()

        if item.get("id") is None:
            raise ValueError("memory observation must include an id or summary")
        return item

    def _find_conflict_index(self, item: dict) -> int | None:
        conflict_key = item.get("conflict_key") or item.get("conflictKey")
        if not conflict_key:
            return None

        item_scope = item.get("scope") if isinstance(item.get("scope"), dict) else {}
        for index, existing in enumerate(self.items):
            existing_key = existing.get("conflict_key") or existing.get("conflictKey")
            existing_scope = existing.get("scope") if isinstance(existing.get("scope"), dict) else {}
            if str(existing_key) == str(conflict_key) and existing_scope == item_scope:
                return index
        return None

    def _mark_conflict_update(self, item: dict, existing: dict) -> None:
        conflict_key = item.get("conflict_key") or item.get("conflictKey")
        item["supersedes"] = existing.get("id")
        item["conflict_resolution"] = {
            "event": "UPDATE",
            "conflict_key": str(conflict_key),
            "resolved_at": int(time.time() * 1000),
        }

    def all(self) -> list[dict]:
        return list(self.items)

    def clear(self) -> None:
        self.items = []
        self._persist()
