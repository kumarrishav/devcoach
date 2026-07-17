"""Thin wrapper around the Nexla ADK.

NOTE: base URL/endpoint shape not yet confirmed (spike pending real
Nexla docs/base URL). This makes a best-effort REST call and raises on
any failure so callers can fall back cleanly — see
services/normalization_service.py's RuleBasedNormalizer fallback, which
is what the app uses by default (settings.use_rule_based_normalizer)
until this is verified against the real API.
"""

from typing import Any

import httpx

from app.config import settings


class NexlaClientError(RuntimeError):
    pass


class NexlaClient:
    def __init__(self) -> None:
        if not settings.nexla_api_key or not settings.nexla_base_url:
            raise NexlaClientError("NEXLA_API_KEY / NEXLA_BASE_URL not configured")
        self._base_url = settings.nexla_base_url.rstrip("/")
        self._api_key = settings.nexla_api_key

    def normalize(self, *, game_id: str, raw_events: list[str], schema: dict[str, Any]) -> dict[str, Any]:
        """Send raw event text + a target JSON schema, get back structured
        JSON matching that schema. Exact endpoint/payload shape is a
        best-effort guess pending the Phase 1 spike against real docs."""
        try:
            with httpx.Client(timeout=15.0) as client:
                response = client.post(
                    f"{self._base_url}/normalize",
                    headers={"Authorization": f"Bearer {self._api_key}"},
                    json={"game_id": game_id, "raw_events": raw_events, "schema": schema},
                )
                response.raise_for_status()
                return response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise NexlaClientError(f"Nexla normalize call failed: {exc}") from exc
