from app.games.base import get_profile, registered_game_ids, register
from app.games.golf.profile import GolfProfile

# Registering a new game is additive: implement a GameProfile and add one
# line here. No other file changes.
register(GolfProfile())

__all__ = ["get_profile", "registered_game_ids", "register"]
