from pydantic import BaseModel

from app.config import settings
from app.games.base import GameProfile
from app.integrations.nexla_client import NexlaClient, NexlaClientError


def normalize(profile: GameProfile, raw_events: list[str]) -> BaseModel:
    """Turns raw Event text into the game's canonical normalized context.
    Tries Nexla first (unless explicitly disabled); falls back to the
    profile's own rule-based normalizer on any failure so a flaky/unconfigured
    Nexla call never blocks the demo — see plan risk-flag on Nexla spike."""
    if not settings.use_rule_based_normalizer:
        try:
            client = NexlaClient()
            schema = profile.context_schema.model_json_schema()
            payload = client.normalize(game_id=profile.game_id, raw_events=raw_events, schema=schema)
            return profile.context_schema.model_validate(payload)
        except NexlaClientError:
            pass  # fall through to rule-based

    return profile.fallback_normalize(raw_events)
