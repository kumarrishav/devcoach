from sqlalchemy import select
from sqlalchemy.orm import Session as DbSession

from app.db.models import GameEmbedding
from app.llm.port import LLMProviderPort


def retrieve(db: DbSession, llm: LLMProviderPort, *, game_id: str, query: str, top_k: int = 4) -> list[str]:
    """Namespaced pgvector retrieval — always filtered by game_id so one
    game's knowledge never leaks into another's reasoning, even though it's
    a single shared table."""
    [query_embedding] = llm.embed([query])
    stmt = (
        select(GameEmbedding)
        .where(GameEmbedding.game_id == game_id)
        .order_by(GameEmbedding.embedding.cosine_distance(query_embedding))
        .limit(top_k)
    )
    rows = db.scalars(stmt).all()
    return [row.content for row in rows]
