from brain.brain_interface import BrainProtocol, BrainResponse
from session.exceptions import BrainFailure


class OpenAIBrain:
    """
    Vendor adapter: OpenAI-compatible API (works with the teacher's LiteLLM proxy).
    This is the ONLY file that imports openai.

    .env:
        BRAIN_PROVIDER=openai
        BRAIN_MODEL=gemini-2.5-flash
        BRAIN_API_KEY=sk-xxxxx
        BRAIN_API_BASE=https://litellm.netdb.csie.ncku.edu.tw
    """

    def __init__(self, model: str, api_key: str, api_base: str = ""):
        try:
            import openai as _openai
        except ImportError:
            raise RuntimeError("pip install openai")

        self._model = model
        self._client = _openai.OpenAI(
            api_key=api_key,
            base_url=api_base or None,
        )

    @property
    def model_name(self) -> str:
        return self._model

    def chat(
        self,
        messages: list[dict],
        temperature: float = 0.0,
        max_tokens: int = 1024,
    ) -> BrainResponse:
        try:
            resp = self._client.chat.completions.create(
                model=self._model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            usage = resp.usage
            return BrainResponse(
                content=resp.choices[0].message.content.strip(),
                model_used=self._model,
                input_tokens=usage.prompt_tokens if usage else 0,
                output_tokens=usage.completion_tokens if usage else 0,
                raw=resp.model_dump() if hasattr(resp, "model_dump") else {},
            )
        except Exception as e:
            raise BrainFailure(str(e), retryable=True) from e

    def health_check(self) -> bool:
        try:
            r = self.chat([{"role": "user", "content": "ping"}], max_tokens=4)
            return bool(r.content)
        except BrainFailure:
            return False
