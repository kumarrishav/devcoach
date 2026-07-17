"""Client for Nexla's MCP-as-a-Service gateway (nexla-mcpaas).

This is the real, working Nexla integration — a purpose-built MCP tool
server (`golf-course-finder`) exposing `nexset_read_golf_courses_nearby`,
which queries OpenStreetMap Overpass for real golf courses near a
lat/lon. Confirmed working via direct JSON-RPC calls (see spike). Distinct
from Nexla's core data-integration platform, which turned out too heavy
for the normalization use case (see normalization_service.py).
"""

from typing import Any

import httpx

from app.config import settings

_MCP_URL = "https://api-genai.nexla.io/mcp/service_key/golf-course-finder-782uyp0q3"
_TOOL_NAME = "nexset_read_golf_courses_nearby"


class NexlaMcpError(RuntimeError):
    pass


def find_golf_courses_nearby(
    *, latitude: float, longitude: float, radius_m: int = 8000, limit: int = 15
) -> list[dict[str, Any]]:
    """Returns [{name, lat, lon}, ...] for real golf courses near the given
    point, sourced live from OpenStreetMap via Nexla's MCP tool."""
    if not settings.nexla_api_key:
        raise NexlaMcpError("NEXLA_API_KEY not configured")

    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": _TOOL_NAME,
            "arguments": {
                "latitude": str(latitude),
                "longitude": str(longitude),
                "radius": str(radius_m),
                "limit_1": str(limit),
            },
        },
    }
    try:
        with httpx.Client(timeout=20.0) as client:
            response = client.post(
                _MCP_URL,
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json, text/event-stream",
                    "Authorization": f"Bearer {settings.nexla_api_key}",
                },
                json=payload,
            )
            response.raise_for_status()
            body = response.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise NexlaMcpError(f"Nexla MCP call failed: {exc}") from exc

    if "error" in body:
        raise NexlaMcpError(f"Nexla MCP tool error: {body['error']}")

    return _parse_courses(body)


def _parse_courses(body: dict[str, Any]) -> list[dict[str, Any]]:
    import json

    try:
        outer_text = body["result"]["content"][0]["text"]
        inner = json.loads(outer_text)
        payload = inner["structuredContent"]["data"]["payload"]
        columns = {c["name"]: c["values"] for c in payload["columns"]}
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise NexlaMcpError(f"Unexpected Nexla MCP response shape: {exc}") from exc

    centers = columns.get("center", [])
    tags = columns.get("tags", [])
    courses = []
    for center, tag in zip(centers, tags):
        name = tag.get("name")
        if not name:
            continue
        courses.append({"name": name, "lat": center.get("lat"), "lon": center.get("lon")})
    return courses
