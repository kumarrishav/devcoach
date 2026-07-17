from typing import Any, TypedDict


class AgentState(TypedDict, total=False):
    session_id: str
    game_id: str
    player_id: str
    events: list[str]
    normalized_context: dict[str, Any]
    prior_plan: dict[str, Any] | None

    retrieval_chunks: list[str]
    retrieval_used: bool

    web_search_used: bool
    web_search_results: list[dict[str, Any]] | None

    diagnosis: dict[str, Any]
    observations: dict[str, Any]
    updated_plan: dict[str, Any]
    drills: list[dict[str, str]]
