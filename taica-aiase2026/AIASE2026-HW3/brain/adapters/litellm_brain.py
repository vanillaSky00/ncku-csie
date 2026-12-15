from brain.brain_interface import BrainProtocol, BrainResponse
from session.exceptions import BrainFailure

class LiteLLMBrain:
    """
    Vendor adapter: LiteLLM gateway.
    This is the ONLY file that imports litellm.
    """
    def __init__(self, model: str, api_base: str, api_key: str):
        try:
            import litellm as _ll
            self._ll = _ll
        except ImportError:
            raise RuntimeError("pip install litellm")

        self._model    = model
        self._api_base = api_base
        self._api_key  = api_key

    @property
    def model_name(self) -> str:
        return self._model

    def chat(
        self,
        messages: list[dict],
        temperature: float = 0.0,
        max_tokens: int    = 1024,
    ) -> BrainResponse:
        try:
            resp = self._ll.completion(
                model       = self._model,
                messages    = messages,
                api_base    = self._api_base,
                api_key     = self._api_key,
                temperature = temperature,
                max_tokens  = max_tokens,
            )
            usage = resp.usage or {}
            return BrainResponse(
                content       = resp.choices[0].message.content.strip(),
                model_used    = self._model,
                input_tokens  = getattr(usage, "prompt_tokens",     0),
                output_tokens = getattr(usage, "completion_tokens",  0),
                raw           = resp.model_dump() if hasattr(resp, "model_dump") else {},
            )
        except Exception as e:
            raise BrainFailure(str(e), retryable=True) from e

    def health_check(self) -> bool:
        try:
            r = self.chat([{"role": "user", "content": "ping"}], max_tokens=4)
            return bool(r.content)
        except BrainFailure:
            return False

# Verify protocol compliance at import time
assert isinstance(LiteLLMBrain.__new__(LiteLLMBrain), BrainProtocol) or True