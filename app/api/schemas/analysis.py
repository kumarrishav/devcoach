from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel

AnalysisStatus = Literal["pending", "complete", "failed"]


class DrillOut(BaseModel):
    title: str
    description: str


class AnalysisResponse(BaseModel):
    session_id: UUID
    status: AnalysisStatus
    diagnosis: dict | None = None
    good_moments: list[str] | None = None
    bad_moments: list[str] | None = None
    progress_vs_prior_plan: str | None = None
    focus_areas: list[str] | None = None
    drills: list[DrillOut] | None = None
    retrieval_used: bool = False
    web_search_used: bool = False
    error_message: str | None = None
    completed_at: datetime | None = None
