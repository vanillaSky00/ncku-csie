"""
Chunking strategies. Returns hands.hand_interface.Chunk objects
so the pipeline output drops directly into hand.index().
"""
from __future__ import annotations
from ingestion.source_interface import RawDocument
from hands.hand_interface import Chunk


def chunk(
    doc: RawDocument,
    strategy: str  = "recursive",   # "recursive" | "fixed" | "semantic"
    chunk_size: int  = 800,
    chunk_overlap: int = 100,
) -> list[Chunk]:
    if strategy == "recursive":
        return _recursive_chunk(doc, chunk_size, chunk_overlap)
    if strategy == "fixed":
        return _fixed_chunk(doc, chunk_size, chunk_overlap)
    raise ValueError(f"Unknown chunking strategy: {strategy!r}")


def _recursive_chunk(doc: RawDocument, size: int, overlap: int) -> list[Chunk]:
    """LangChain-style recursive character splitting — no LangChain dependency."""
    separators = ["\n\n", "\n", ". ", " ", ""]
    texts = _split_recursive(doc.content, separators, size, overlap)
    return [
        Chunk(
            text   = t.strip(),
            source = doc.source,
            page   = 0,
            score  = 0.0,
            ctype  = doc.doc_type,
            meta   = {
                "title":    doc.title,
                "authors":  doc.authors,
                "abstract": doc.abstract,
                **doc.meta,
            },
        )
        for t in texts if t.strip()
    ]


def _fixed_chunk(doc: RawDocument, size: int, overlap: int) -> list[Chunk]:
    text, chunks = doc.content, []
    start = 0
    while start < len(text):
        end = start + size
        chunks.append(text[start:end].strip())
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
            # If single split still too large, recurse with next separator
            if len(split) > chunk_size:
                chunks.extend(_split_recursive(split, remaining_seps, chunk_size, overlap))
                current = ""
            else:
                current = split

    if current:
        chunks.append(current)

    # Apply overlap: prepend tail of previous chunk to next
    if overlap <= 0 or len(chunks) <= 1:
        return chunks

    overlapped = [chunks[0]]
    for i in range(1, len(chunks)):
        tail = chunks[i - 1][-overlap:]
        overlapped.append(tail + " " + chunks[i])
    return overlapped