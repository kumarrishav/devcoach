from typing import Any

# Small static drill library, keyed by fault category. Deliberately a plain
# dict for the hackathon build (see plan risk-flag: dynamic content pipelines
# are out of scope) — swap for a real content source post-hackathon.
_DRILL_LIBRARY: dict[str, list[dict[str, str]]] = {
    "slice": [
        {
            "title": "Gate drill for path",
            "description": "Set two alignment sticks just outside the ball forming a "
            "gate; hit 15 balls focusing on swinging in-to-out through the gate.",
        },
        {
            "title": "Slow-motion takeaway drill",
            "description": "10 reps at 25% speed keeping the clubface square through "
            "the takeaway to feel the difference from an open face.",
        },
    ],
    "putting": [
        {
            "title": "Gate putting drill",
            "description": "Set two tees just wider than the putter head 6 inches "
            "in front of the ball; putt 20 balls through without touching the tees.",
        },
    ],
    "chipping": [
        {
            "title": "Landing spot drill",
            "description": "Place a towel as a landing target for 15 chips, "
            "focusing on ball-first contact.",
        },
    ],
}

DRILL_LOOKUP_TOOL = {
    "type": "function",
    "function": {
        "name": "lookup_golf_drills",
        "description": "Look up drills from the golf coaching drill library for a "
        "specific fault category (e.g. 'slice', 'putting', 'chipping').",
        "parameters": {
            "type": "object",
            "properties": {
                "fault_category": {
                    "type": "string",
                    "description": "The fault category to fetch drills for.",
                }
            },
            "required": ["fault_category"],
        },
    },
}


def lookup_golf_drills(fault_category: str) -> list[dict[str, str]]:
    return _DRILL_LIBRARY.get(fault_category.lower().strip(), [])


def golf_tools() -> list[dict[str, Any]]:
    return [DRILL_LOOKUP_TOOL]
