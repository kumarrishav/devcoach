from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session as DbSession

from app.api.schemas.session import SessionCreateRequest, SessionResponse
from app.background.jobs import run_analysis_job
from app.config import settings
from app.db.models import GameSession
from app.db.session import get_db
from app.services import capture_service
from app.services.capture_service import SessionNotFound

router = APIRouter(prefix="/sessions", tags=["sessions"])


def _to_response(session: GameSession) -> SessionResponse:
    return SessionResponse(
        id=session.id,
        player_id=session.player_id,
        game_id=session.game_id,
        status=session.status,
        course_name=session.course_name,
        started_at=session.started_at,
        stopped_at=session.stopped_at,
    )


@router.get("", response_model=list[SessionResponse])
def list_sessions(
    player_id: UUID | None = None, game_id: str | None = None, db: DbSession = Depends(get_db)
) -> list[SessionResponse]:
    player_id = player_id or UUID(settings.demo_player_id)
    sessions = capture_service.list_sessions(db, player_id=player_id, game_id=game_id)
    return [_to_response(s) for s in sessions]


@router.post("", response_model=SessionResponse, status_code=201)
def create_session(body: SessionCreateRequest, db: DbSession = Depends(get_db)) -> SessionResponse:
    player_id = body.player_id or UUID(settings.demo_player_id)
    session = capture_service.create_session(
        db, player_id=player_id, game_id=body.game_id, course_name=body.course_name
    )
    return _to_response(session)


@router.get("/{session_id}", response_model=SessionResponse)
def get_session(session_id: UUID, db: DbSession = Depends(get_db)) -> SessionResponse:
    try:
        session = capture_service.get_session(db, session_id)
    except SessionNotFound:
        raise HTTPException(status_code=404, detail="session not found")
    return _to_response(session)


@router.post("/{session_id}/stop", response_model=SessionResponse, status_code=202)
def stop_session(
    session_id: UUID, background_tasks: BackgroundTasks, db: DbSession = Depends(get_db)
) -> SessionResponse:
    try:
        session = capture_service.stop_session(db, session_id)
    except SessionNotFound:
        raise HTTPException(status_code=404, detail="session not found")
    background_tasks.add_task(run_analysis_job, session_id)
    return _to_response(session)


@router.delete("/{session_id}", status_code=204)
def delete_session(session_id: UUID, db: DbSession = Depends(get_db)) -> None:
    try:
        capture_service.delete_session(db, session_id)
    except SessionNotFound:
        raise HTTPException(status_code=404, detail="session not found")
