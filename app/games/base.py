from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel

NodeName = str  # "plan" | "act" | "observe" | "correct"


class GameProfile(ABC):
    """Contract every game implements independently. The Coaching Agent
    Service (agent/graph.py) is game-blind: it only ever calls through this
    interface, never imports a specific game's module. Adding a new game
    means writing a new GameProfile + registering it below — zero changes to
    the graph builder or to any other profile."""

    game_id: str
    display_name: str

    @property
    @abstractmethod
    def context_schema(self) -> type[BaseModel]:
        """Pydantic model describing this game's normalized session context
        shape (what the Normalization Layer / Nexla must produce)."""
        ...

    @abstractmethod
    def prompt_for(self, node: NodeName) -> str:
        """System prompt for one of the four graph nodes: plan/act/observe/correct."""
        ...

    @abstractmethod
    def tools(self) -> list[dict[str, Any]]:
        """Domain-specific tool schemas (OpenAI tool-calling format) this
        game's agent may call during the Act node, in addition to the
        game-agnostic retrieval/web-search tools the graph always provides."""
        ...

    @abstractmethod
    def rubric(self) -> dict[str, Any]:
        """What 'good/bad/improving' means in this domain — used to shape the
        Observe node's comparison and the final analysis structure."""
        ...

    @abstractmethod
    def fallback_normalize(self, raw_events: list[str]) -> BaseModel:
        """Rule-based normalization used when Nexla is unavailable/unconfigured
        (see services/normalization_service.py). Each game owns its own
        fallback — adding/fixing one game's fallback never touches another's."""
        ...

    @property
    def namespace(self) -> str:
        """pgvector retrieval namespace — defaults to game_id, kept as its
        own property in case a game ever needs a different partition key."""
        return self.game_id


_REGISTRY: dict[str, GameProfile] = {}


def register(profile: GameProfile) -> None:
    _REGISTRY[profile.game_id] = profile


def get_profile(game_id: str) -> GameProfile:
    try:
        return _REGISTRY[game_id]
    except KeyError:
        raise ValueError(f"no GameProfile registered for game_id={game_id!r}") from None


def registered_game_ids() -> list[str]:
    return list(_REGISTRY.keys())
