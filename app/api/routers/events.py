from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DbSession

from app.api.schemas.event import EventCreateRequest, EventResponse
from app.db.session import get_db
from app.services import capture_service
from app.services.capture_service import SessionNotFound

router = APIRouter(prefix="/sessions", tags=["events"])


@router.post("/{session_id}/events", response_model=EventResponse, status_code=201)
def create_event(session_id: UUID, body: EventCreateRequest, db: DbSession = Depends(get_db)) -> EventResponse:
    try:
        event = capture_service.add_event(db, session_id, text=body.text)
    except SessionNotFound:
        raise HTTPException(status_code=404, detail="session not found")
    return EventResponse(
        id=event.id, session_id=event.session_id, text=event.text_, created_at=event.created_at
    )


@router.get("/{session_id}/events", response_model=list[EventResponse])
def list_events(session_id: UUID, db: DbSession = Depends(get_db)) -> list[EventResponse]:
    try:
        events = capture_service.list_events(db, session_id)
    except SessionNotFound:
        raise HTTPException(status_code=404, detail="session not found")
    return [
        EventResponse(id=e.id, session_id=e.session_id, text=e.text_, created_at=e.created_at)
        for e in events
    ]
