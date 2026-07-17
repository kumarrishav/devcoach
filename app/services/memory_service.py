import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session as DbSession

from app.db.models import PlayerMemory

# NOTE: durable coaching-plan memory is Postgres-backed (player_memory
# table), not Zero.xyz. Zero.xyz turned out to be an agent capability-search
# + payment marketplace (wallet-based, x402/USDC), not an identity/memory
# store — see app/integrations/zero_search.py for where it's actually used
# (the web_search tool's capability-discovery path). Keeping a single real
# store here rather than a fake "try Zero, fall back to Postgres" path that
# would never actually reach Zero.


def read_plan(db: DbSession, player_id: uuid.UUID, game_id: str) -> dict[str, Any] | None:
    """Read a player's durable coaching plan (from a prior session's
    Self-Correct step). Returns None on a player's first-ever session, or
    if no plan has been written yet for this game."""
    row = db.scalar(
        select(PlayerMemory).where(PlayerMemory.player_id == player_id, PlayerMemory.game_id == game_id)
    )
    return row.plan if row else None


def write_plan(db: DbSession, player_id: uuid.UUID, game_id: str, plan: dict[str, Any]) -> None:
    """Write the updated coaching plan produced by the Self-Correct node —
    this is what closes the loop for the player's next session."""
    row = db.scalar(
        select(PlayerMemory).where(PlayerMemory.player_id == player_id, PlayerMemory.game_id == game_id)
    )
    if row is None:
        db.add(PlayerMemory(player_id=player_id, game_id=game_id, plan=plan))
    else:
        row.plan = plan
    db.commit()
