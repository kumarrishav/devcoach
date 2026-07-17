from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class EventCreateRequest(BaseModel):
    text: str = Field(min_length=1)


class EventResponse(BaseModel):
    id: UUID
    session_id: UUID
    text: str
    created_at: datetime
