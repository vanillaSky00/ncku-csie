"""
Chunking strategies. Returns hands.hand_interface.Chunk objects
so the pipeline output drops directly into hand.index().

Strategies
----------
"recursive"        — langchain RecursiveCharacterTextSplitter (default, production-grade)
"fixed"            — langchain CharacterTextSplitter with no separator (pure fixed-size)
"recursive_custom" — hand-rolled recursive splitter (no external deps, swappable)
"fixed_custom"     — hand-rolled sliding-window splitter (no external deps, swappable)

To swap the default, change the `strategy` default below or pass it from IngestionSettings.
"""
from __future__ import annotations
from ingestion.source_interface import RawDocument
from hands.hand_interface import Chunk


def chunk(
    doc: RawDocument,
    strategy: str  = "recursive",   # "recursive" | "fixed" | "recursive_custom" | "fixed_custom"
    chunk_size: int  = 800,
    chunk_overlap: int = 100,
) -> list[Chunk]:
    if strategy == "recursive":
        return _langchain_recursive(doc, chunk_size, chunk_overlap)
    if strategy == "fixed":
        return _langchain_fixed(doc, chunk_size, chunk_overlap)
    if strategy == "recursive_custom":
        return _recursive_chunk(doc, chunk_size, chunk_overlap)
    if strategy == "fixed_custom":
        return _fixed_chunk(doc, chunk_size, chunk_overlap)
    raise ValueError(f"Unknown chunking strategy: {strategy!r}")


# ---------------------------------------------------------------------------
# Package-backed strategies (default)
# ---------------------------------------------------------------------------

def _langchain_recursive(doc: RawDocument, size: int, overlap: int) -> list[Chunk]:
    """RecursiveCharacterTextSplitter — splits on paragraphs → sentences → words."""
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=size,
        chunk_overlap=overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    meta = {"title": doc.title, "authors": doc.authors, "abstract": doc.abstract, **doc.meta}
    return [
        Chunk(text=t, source=doc.source, page=0, score=0.0, ctype=doc.doc_type, meta=meta)
        for t in splitter.split_text(doc.content)
        if t.strip()
    ]


def _langchain_fixed(doc: RawDocument, size: int, overlap: int) -> list[Chunk]:
    """CharacterTextSplitter with no separator — pure fixed-size sliding window."""
    from langchain_text_splitters import CharacterTextSplitter

    splitter = CharacterTextSplitter(
        chunk_size=size,
        chunk_overlap=overlap,
        separator="",
    )
    meta = {"title": doc.title, "authors": doc.authors, "abstract": doc.abstract, **doc.meta}
    return [
        Chunk(text=t, source=doc.source, page=0, score=0.0, ctype=doc.doc_type, meta=meta)
        for t in splitter.split_text(doc.content)
        if t.strip()
    ]


# ---------------------------------------------------------------------------
# Custom strategies (vendor-free, swappable fallbacks)
# ---------------------------------------------------------------------------

def _recursive_chunk(doc: RawDocument, size: int, overlap: int) -> list[Chunk]:
    """Hand-rolled recursive character splitting — no external deps."""
    separators = ["\n\n", "\n", ". ", " ", ""]
    texts = _split_recursive(doc.content, separators, size, overlap)
    meta = {"title": doc.title, "authors": doc.authors, "abstract": doc.abstract, **doc.meta}
    return [
        Chunk(text=t.strip(), source=doc.source, page=0, score=0.0, ctype=doc.doc_type, meta=meta)
        for t in texts if t.strip()
    ]


def _fixed_chunk(doc: RawDocument, size: int, overlap: int) -> list[Chunk]:
    """Hand-rolled sliding-window fixed-size splitter — no external deps."""
    text, chunks = doc.content, []
    start = 0
    while start < len(text):
        chunks.append(text[start:start + size].strip())
        start += size - overlap
    return [
        Chunk(text=c, source=doc.source, ctype=doc.doc_type, meta=doc.meta)
        for c in chunks if c
    ]


def _split_recursive(
    text: str,
    separators: list[str],
    chunk_size: int,
    overlap: int,
) -> list[str]:
    """Recursively split on separators until chunks are small enough."""
    if not separators:
        return [text]

    sep, remaining_seps = separators[0], separators[1:]
    splits = text.split(sep) if sep else list(text)

    chunks, current = [], ""
    for split in splits:
        candidate = (current + sep + split).strip() if current else split
        if len(candidate) <= chunk_size:
            current = candidate
        else:
            if current:
                chunks.append(current)
            if len(split) > chunk_size:
                chunks.extend(_split_recursive(split, remaining_seps, chunk_size, overlap))
                current = ""
            else:
                current = split

    if current:
        chunks.append(current)

    if overlap <= 0 or len(chunks) <= 1:
        return chunks

    overlapped = [chunks[0]]
    for i in range(1, len(chunks)):
        tail = chunks[i - 1][-overlap:]
        overlapped.append(tail + " " + chunks[i])
    return overlapped
