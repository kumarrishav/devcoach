from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session as DbSession

from app.api.schemas.analysis import AnalysisResponse, DrillOut
from app.db.models import Analysis
from app.db.session import get_db
from app.services import capture_service
from app.services.capture_service import SessionNotFound

router = APIRouter(prefix="/sessions", tags=["analysis"])


@router.get("/{session_id}/analysis", response_model=AnalysisResponse)
def get_analysis(session_id: UUID, db: DbSession = Depends(get_db)) -> AnalysisResponse:
    try:
        capture_service.get_session(db, session_id)  # 404s if the session itself doesn't exist
    except SessionNotFound:
        raise HTTPException(status_code=404, detail="session not found")

    analysis = db.scalar(select(Analysis).where(Analysis.session_id == session_id))
    if analysis is None:
        # No agent run has produced a result yet (session still active, or the
        # Phase 6 background job hasn't written a row).
        return AnalysisResponse(session_id=session_id, status="pending")

    return AnalysisResponse(
        session_id=session_id,
        status=analysis.status,
        diagnosis=analysis.diagnosis,
        good_moments=analysis.good_moments,
        bad_moments=analysis.bad_moments,
        progress_vs_prior_plan=analysis.progress_vs_prior_plan,
        focus_areas=analysis.focus_areas,
        drills=[DrillOut(title=d.title, description=d.description) for d in analysis.drills],
        retrieval_used=analysis.retrieval_used,
        web_search_used=analysis.web_search_used,
        error_message=analysis.error_message,
        completed_at=analysis.completed_at,
    )
