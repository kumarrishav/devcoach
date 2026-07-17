from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel

SessionStatus = Literal["active", "stopping", "analyzing", "complete", "failed"]


class SessionCreateRequest(BaseModel):
    game_id: str
    player_id: UUID | None = None
    course_name: str | None = None


class SessionResponse(BaseModel):
    id: UUID
    player_id: UUID
    game_id: str
    status: SessionStatus
    course_name: str | None = None
    started_at: datetime
    stopped_at: datetime | None = None
