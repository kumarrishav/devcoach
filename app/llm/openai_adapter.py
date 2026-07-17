import json
from typing import Any

from openai import OpenAI

from app.config import settings
from app.llm.port import LLMProviderPort

# The only file in the codebase allowed to import the `openai` SDK directly.
# It's used here purely as a generic OpenAI-compatible HTTP client: chat
# goes to Akash's inference API, embeddings go to Nebius's — neither talks
# to api.openai.com. This one adapter is what "easy to replace AI
# providers" means in practice: swap the base_url/api_key/model here (or
# point both back at OpenAI proper) and nothing else in the codebase changes.


class OpenAICompatibleAdapter(LLMProviderPort):
    def __init__(self) -> None:
        self._chat_client = OpenAI(api_key=settings.akash_api_key, base_url=settings.akash_api_base)
        self._chat_model = settings.akash_model

        self._embed_client = OpenAI(api_key=settings.nebius_api_key, base_url=settings.nebius_api_base)
        self._embed_model = settings.nebius_embedding_model

    def generate(
        self,
        *,
        system: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        response_format: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        kwargs: dict[str, Any] = {
            "model": self._chat_model,
            "messages": [{"role": "system", "content": system}, *messages],
        }
        if tools:
            kwargs["tools"] = tools
        if response_format:
            kwargs["response_format"] = response_format

        completion = self._chat_client.chat.completions.create(**kwargs)
        choice = completion.choices[0].message

        tool_calls = None
        if choice.tool_calls:
            tool_calls = [
                {
                    "id": tc.id,
                    "name": tc.function.name,
                    "arguments": json.loads(tc.function.arguments or "{}"),
                }
                for tc in choice.tool_calls
            ]

        return {"content": choice.content, "tool_calls": tool_calls}

    def embed(self, texts: list[str]) -> list[list[float]]:
        response = self._embed_client.embeddings.create(model=self._embed_model, input=texts)
        return [item.embedding for item in response.data]

    def transcribe(self, audio_bytes: bytes) -> str:
        raise NotImplementedError(
            "STT is client-side (browser Web Speech API) in v1; this adapter "
            "method exists for a future raw-audio client."
        )


_default_provider: LLMProviderPort | None = None


def get_llm_provider() -> LLMProviderPort:
    global _default_provider
    if _default_provider is None:
        _default_provider = OpenAICompatibleAdapter()
    return _default_provider
