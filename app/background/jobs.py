import uuid

from app.services.analysis_service import run_analysis


def run_analysis_job(session_id: uuid.UUID) -> None:
    """Entrypoint FastAPI's BackgroundTasks calls after POST /sessions/{id}/stop
    returns 202. One process, no separate worker/queue — see plan ground rules."""
    run_analysis(session_id)
