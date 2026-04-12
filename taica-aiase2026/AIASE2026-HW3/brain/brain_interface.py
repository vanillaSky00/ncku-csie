from typing import Protocol, runtime_checkable
from dataclasses import dataclass, field

@dataclass
class BrainResponse:
    content: str
    model_used: str
    input_tokens: int  = 0
    output_tokens: int = 0
    raw: dict = field(default_factory=dict)

@runtime_checkable
class BrainProtocol(Protocol):
    """
    Any brain adapter must satisfy this interface.
    No vendor import allowed here.
    """
    @property
    def model_name(self) -> str: ...

    def chat(
        self,
        messages: list[dict],
        temperature: float = 0.0,
        max_tokens: int    = 1024,
    ) -> BrainResponse: ...

    def health_check(self) -> bool: ...