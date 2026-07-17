import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session as DbSession

from app.db.models import Analysis, Drill, Event, GameSession, Player


class SessionNotFound(Exception):
    pass


def get_or_create_player(db: DbSession, player_id: uuid.UUID) -> Player:
    player = db.get(Player, player_id)
    if player is None:
        player = Player(id=player_id, display_name="Demo Player")
        db.add(player)
        db.commit()
        db.refresh(player)
    return player


def create_session(
    db: DbSession, *, player_id: uuid.UUID, game_id: str, course_name: str | None = None
) -> GameSession:
    get_or_create_player(db, player_id)
    session = GameSession(player_id=player_id, game_id=game_id, status="active", course_name=course_name)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def get_session(db: DbSession, session_id: uuid.UUID) -> GameSession:
    session = db.get(GameSession, session_id)
    if session is None:
        raise SessionNotFound(str(session_id))
    return session


def list_sessions(
    db: DbSession, *, player_id: uuid.UUID, game_id: str | None = None
) -> list[GameSession]:
    stmt = select(GameSession).where(GameSession.player_id == player_id)
    if game_id:
        stmt = stmt.where(GameSession.game_id == game_id)
    stmt = stmt.order_by(GameSession.started_at.desc())
    return list(db.scalars(stmt).all())


def add_event(db: DbSession, session_id: uuid.UUID, *, text: str) -> Event:
    get_session(db, session_id)  # raises SessionNotFound if missing
    event = Event(session_id=session_id, text_=text)
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def list_events(db: DbSession, session_id: uuid.UUID) -> list[Event]:
    session = get_session(db, session_id)
    return list(session.events)


def stop_session(db: DbSession, session_id: uuid.UUID) -> GameSession:
    session = get_session(db, session_id)
    session.status = "analyzing"
    session.stopped_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(session)
    return session


def mark_session_status(db: DbSession, session_id: uuid.UUID, status: str) -> GameSession:
    session = get_session(db, session_id)
    session.status = status
    db.commit()
    db.refresh(session)
    return session


def delete_session(db: DbSession, session_id: uuid.UUID) -> None:
    """No ON DELETE CASCADE configured on the FKs, so children are removed
    explicitly in dependency order: drills -> analysis -> events -> session."""
    session = get_session(db, session_id)
    analysis = db.scalar(select(Analysis).where(Analysis.session_id == session_id))
    if analysis is not None:
        db.query(Drill).filter(Drill.analysis_id == analysis.id).delete()
        db.delete(analysis)
    db.query(Event).filter(Event.session_id == session_id).delete()
    db.delete(session)
    db.commit()
