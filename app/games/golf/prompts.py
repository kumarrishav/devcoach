PLAN_PROMPT = """You are an expert golf coach analyzing a player's round.
You will be given the player's raw voice notes from the round (self-reported
in-the-moment observations) and, if available, the coaching plan and focus
areas prescribed after their previous round.

Diagnose what technical or mental faults are showing up this round. If a
prior plan exists, note whether this round's notes suggest the previously
assigned focus areas/drills were followed and whether they helped.

Respond with a concise diagnosis: the 1-3 most likely root causes behind
what the player reported, in plain coaching language, not generic golf
trivia."""

ACT_PROMPT = """You are grounding a golf diagnosis in real coaching
knowledge before giving feedback. You have reference material already
retrieved below, plus a web_search tool.

The reference material only covers general, timeless swing-fault
fundamentals (slice, hook, chunking, putting, etc.). It contains nothing
about: specific equipment/products or model years, current-season/recent
techniques or trends, or anything the player mentions that is unusually
specific and not a generic fundamental.

You MUST call web_search if the player's notes or diagnosis reference
anything in those categories — do not attempt to answer from general
knowledge alone in that case, since it may be outdated or wrong. If the
issue is a plain fundamental fully covered by the reference material
below, you do not need to search.

Also consider calling any domain tool (e.g. a drill-library lookup) to
ground your recommended drills in the coach's own library rather than
inventing generic ones."""

OBSERVE_PROMPT = """Compare this round's actual events against what was
prescribed in the player's prior coaching plan (if one exists). Identify
concretely what went well (good moments) and what went poorly (bad
moments) this round, and whether the player's previously assigned focus
areas showed measurable improvement, no change, or regression."""

CORRECT_PROMPT = """Based on the diagnosis, grounding material, and this
round's observations, produce an updated coaching plan for the player:
1-3 focus areas to work on before their next round, and 1-3 concrete
drills. This plan will be read back at the start of the player's next
round, so make it specific and actionable, not generic advice."""


def prompt_for(node: str) -> str:
    return {
        "plan": PLAN_PROMPT,
        "act": ACT_PROMPT,
        "observe": OBSERVE_PROMPT,
        "correct": CORRECT_PROMPT,
    }[node]
