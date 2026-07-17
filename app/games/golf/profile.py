from typing import Any

from pydantic import BaseModel, Field

from app.games.base import GameProfile, NodeName
from app.games.golf.prompts import prompt_for
from app.games.golf.rubric import GOLF_RUBRIC
from app.games.golf.tools import golf_tools


class GolfSessionContext(BaseModel):
    """Normalized shape the Normalization Layer (Nexla) must produce from a
    golf session's raw Events before the agent graph can reason over it."""

    game_id: str = "golf"
    raw_events: list[str] = Field(default_factory=list)
    holes_mentioned: list[int] = Field(default_factory=list)
    clubs_mentioned: list[str] = Field(default_factory=list)
    self_reported_issues: list[str] = Field(default_factory=list)
    summary: str | None = None


class GolfProfile(GameProfile):
    game_id = "golf"
    display_name = "Golf"

    @property
    def context_schema(self) -> type[BaseModel]:
        return GolfSessionContext

    def prompt_for(self, node: NodeName) -> str:
        return prompt_for(node)

    def tools(self) -> list[dict[str, Any]]:
        return golf_tools()

    def rubric(self) -> dict[str, Any]:
        return GOLF_RUBRIC

    def fallback_normalize(self, raw_events: list[str]) -> BaseModel:
        from app.games.golf.normalizer import rule_based_normalize  # avoid circular import

        return rule_based_normalize(raw_events)
