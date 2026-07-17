from typing import Any, Protocol


class LLMProviderPort(Protocol):
    """Single interface every component goes through to talk to a model
    provider. No component outside one adapter implementation should ever
    import a provider SDK directly — this is what makes the provider
    swappable."""

    def generate(
        self,
        *,
        system: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        response_format: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Returns a normalized response dict:
        {"content": str | None, "tool_calls": list[dict] | None}
        """
        ...

    def embed(self, texts: list[str]) -> list[list[float]]:
        ...

    def transcribe(self, audio_bytes: bytes) -> str:
        """Unused in v1 — STT happens client-side in the browser. Kept on the
        port for a future mobile/raw-audio client so the interface doesn't
        need to change later."""
        ...
