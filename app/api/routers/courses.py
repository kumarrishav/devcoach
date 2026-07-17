from fastapi import APIRouter, HTTPException, Query

from app.api.schemas.course import CourseOut
from app.integrations.nexla_mcp_client import NexlaMcpError, find_golf_courses_nearby

router = APIRouter(prefix="/courses", tags=["courses"])


@router.get("/nearby", response_model=list[CourseOut])
def nearby_courses(
    lat: float = Query(...), lon: float = Query(...), radius_m: int = Query(8000, le=40000)
) -> list[CourseOut]:
    """Real golf courses near a point, sourced live from OpenStreetMap via
    Nexla's MCP gateway (nexla-mcpaas) — the genuine Nexla sponsor
    integration, distinct from the normalization fallback."""
    try:
        courses = find_golf_courses_nearby(latitude=lat, longitude=lon, radius_m=radius_m)
    except NexlaMcpError as exc:
        raise HTTPException(status_code=502, detail=f"course lookup unavailable: {exc}")
    return [CourseOut(**c) for c in courses]
