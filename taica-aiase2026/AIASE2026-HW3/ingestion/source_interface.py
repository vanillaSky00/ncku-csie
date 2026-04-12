"""
Shared contract for all source adapters.
No vendor imports. No file I/O. Just types.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable


@dataclass
class RawDocument:
    """
    One document as returned by any source adapter.
    Downstream pipeline (cleaner → chunker → indexer) works
    exclusively with this type — never with source-specific objects.
    """
    content:  str                       # raw text
    source:   str                       # human-readable origin (URL, filepath)
    doc_type: str = "text"              # "arxiv" | "pdf" | "markdown" | "web"
    title:    str = ""
    authors:  list[str] = field(default_factory=list)
    abstract: str = ""
    meta:     dict = field(default_factory=dict)  # anything extra


@runtime_checkable
class SourceProtocol(Protocol):
    """
    Any source adapter must satisfy this interface.
    fetch() takes a locator (URL, path, arxiv ID) and returns documents.
    """
    @property
    def name(self) -> str: ...

    def can_handle(self, locator: str) -> bool:
        """Return True if this adapter knows how to fetch this locator."""
        ...

    def fetch(self, locator: str) -> list[RawDocument]:
        """
        Fetch one or more documents from the locator.
        Raises SourceFailure on unrecoverable error.
        """
        ...

    def health_check(self) -> bool: ...