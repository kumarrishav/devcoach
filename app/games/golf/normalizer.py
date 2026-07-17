import re

from app.games.golf.profile import GolfSessionContext

_HOLE_RE = re.compile(r"\bhole\s+(\d{1,2})\b", re.IGNORECASE)
_CLUBS = [
    "driver", "3 wood", "5 wood", "hybrid",
    *[f"{n} iron" for n in range(3, 10)],
    "pitching wedge", "sand wedge", "lob wedge", "putter",
]
_ISSUE_KEYWORDS = [
    "slice", "hook", "chunk", "thin", "shank", "three-putt", "3-putt",
    "duff", "top", "push", "pull", "yip",
]


def rule_based_normalize(raw_events: list[str]) -> GolfSessionContext:
    holes: set[int] = set()
    clubs: set[str] = set()
    issues: set[str] = set()

    for text in raw_events:
        lower = text.lower()
        for match in _HOLE_RE.finditer(lower):
            holes.add(int(match.group(1)))
        for club in _CLUBS:
            if club in lower:
                clubs.add(club)
        for issue in _ISSUE_KEYWORDS:
            if issue in lower:
                issues.add(issue)

    return GolfSessionContext(
        raw_events=raw_events,
        holes_mentioned=sorted(holes),
        clubs_mentioned=sorted(clubs),
        self_reported_issues=sorted(issues),
        summary=None,
    )
