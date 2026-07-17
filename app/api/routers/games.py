from fastapi import APIRouter

from app.api.schemas.game import GameSummary
from app.games import get_profile, registered_game_ids

router = APIRouter(prefix="/games", tags=["games"])


@router.get("", response_model=list[GameSummary])
def list_games() -> list[GameSummary]:
    return [
        GameSummary(id=game_id, name=get_profile(game_id).display_name)
        for game_id in registered_game_ids()
    ]
