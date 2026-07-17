import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session as DbSession

from app.agent.graph import build_graph
from app.db.models import Analysis, Drill
from app.db.session import SessionLocal
from app.games import get_profile
from app.llm.openai_adapter import get_llm_provider
from app.services import capture_service, memory_service
from app.services.normalization_service import normalize


def run_analysis(session_id: uuid.UUID) -> None:
    """Runs the full Plan->Act->Observe->Correct agent loop for a stopped
    session and persists the result. Invoked as a background task from
    POST /sessions/{id}/stop — must never raise into the request path, so
    failures are caught and written to the analyses row as status=failed."""
    db: DbSession = SessionLocal()
    try:
        session = capture_service.get_session(db, session_id)
        events = [e.text_ for e in capture_service.list_events(db, session_id)]
        profile = get_profile(session.game_id)
        llm = get_llm_provider()

        analysis_row = Analysis(session_id=session_id, status="pending")
        db.add(analysis_row)
        db.commit()
        db.refresh(analysis_row)

        try:
            context = normalize(profile, events)
            prior_plan = memory_service.read_plan(db, session.player_id, session.game_id)

            graph = build_graph(profile, llm, db)
            final_state = graph.invoke(
                {
                    "session_id": str(session_id),
                    "game_id": session.game_id,
                    "player_id": str(session.player_id),
                    "events": events,
                    "normalized_context": context.model_dump(),
                    "prior_plan": prior_plan,
                }
            )

            memory_service.write_plan(db, session.player_id, session.game_id, final_state["updated_plan"])

            analysis_row.status = "complete"
            analysis_row.diagnosis = final_state["diagnosis"]
            analysis_row.good_moments = final_state["observations"].get("good_moments", [])
            analysis_row.bad_moments = final_state["observations"].get("bad_moments", [])
            analysis_row.progress_vs_prior_plan = final_state["observations"].get("progress_vs_prior_plan")
            analysis_row.focus_areas = final_state["updated_plan"].get("focus_areas", [])
            analysis_row.retrieval_used = final_state["retrieval_used"]
            analysis_row.web_search_used = final_state["web_search_used"]
            for drill in final_state.get("drills", []):
                if isinstance(drill, dict) and "title" in drill and "description" in drill:
                    db.add(
                        Drill(
                            analysis_id=analysis_row.id,
                            title=drill["title"],
                            description=drill["description"],
                        )
                    )
            analysis_row.completed_at = datetime.now(timezone.utc)
            db.commit()

            capture_service.mark_session_status(db, session_id, "complete")

        except Exception as exc:  # noqa: BLE001 - must never crash the background task
            analysis_row.status = "failed"
            analysis_row.error_message = str(exc)
            db.commit()
            capture_service.mark_session_status(db, session_id, "failed")

    finally:
        db.close()
