from typing import Protocol, runtime_checkable
from dataclasses import dataclass, field

@dataclass
class Chunk:
    text:   str
    source: str         = ""
    page:   int         = 0
    score:  float       = 0.0
    ctype:  str         = "text"   # "Table" | "NarrativeText" | "Image" etc.
    meta:   dict        = field(default_factory=dict)

@dataclass
class HandResult:
    chunks:    list[Chunk]
    hand_name: str
    latency_ms: float = 0.0

@runtime_checkable
class HandProtocol(Protocol):
    """
    Any hand adapter must satisfy this interface.
    No vendor import allowed here.
    """
    @property
    def name(self) -> str: ...

    def retrieve(self, query: str, k: int = 5) -> HandResult: ...

    def index(self, chunks: list[Chunk]) -> None: ...

    def health_check(self) -> bool: ...