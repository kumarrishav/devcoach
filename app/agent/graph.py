import json
from typing import Any

from langgraph.graph import END, StateGraph
from sqlalchemy.orm import Session as DbSession

from app.agent.state import AgentState
from app.agent.tool_runner import run_with_tools
from app.agent.tools.retrieval import retrieve
from app.agent.tools.web_search import WEB_SEARCH_TOOL, web_search
from app.games.base import GameProfile
from app.llm.port import LLMProviderPort


def _parse_json_loosely(text: str | None) -> dict[str, Any]:
    if not text:
        return {"summary": ""}
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.startswith("json"):
            text = text[4:]
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return {"summary": text}


def build_graph(profile: GameProfile, llm: LLMProviderPort, db: DbSession):
    """Game-blind: only ever calls through `profile` (prompt_for/tools/
    rubric/namespace) and the game-agnostic retrieval/web-search tools.
    Zero domain-specific strings live in this file — adding a new game means
    writing a new GameProfile, never touching this graph."""

    def plan_node(state: AgentState) -> dict[str, Any]:
        payload = {
            "normalized_context": state["normalized_context"],
            "prior_plan": state.get("prior_plan"),
        }
        result = llm.generate(
            system=profile.prompt_for("plan") + "\n\nRespond as a JSON object with keys: "
            "summary (string), likely_causes (array of strings), "
            "prior_plan_followed (boolean or null if no prior plan).",
            messages=[{"role": "user", "content": json.dumps(payload, default=str)}],
        )
        return {"diagnosis": _parse_json_loosely(result["content"])}

    def act_node(state: AgentState) -> dict[str, Any]:
        query = state["diagnosis"].get("summary") or " ".join(state["events"])
        chunks = retrieve(db, llm, game_id=profile.namespace, query=query, top_k=4)

        tools = [WEB_SEARCH_TOOL, *profile.tools()]
        executors = {
            "web_search": lambda query: web_search(query),
        }
        for tool_def in profile.tools():
            name = tool_def["function"]["name"]
            # Golf's lookup_golf_drills etc. — resolved dynamically so this
            # file never imports a game-specific function directly.
            executors[name] = _resolve_game_tool_executor(profile, name)

        payload = {"diagnosis": state["diagnosis"], "retrieved_knowledge": chunks}
        result, tool_log = run_with_tools(
            llm,
            system=profile.prompt_for("act"),
            messages=[{"role": "user", "content": json.dumps(payload, default=str)}],
            tools=tools,
            executors=executors,
        )

        web_used = any(t["name"] == "web_search" for t in tool_log)
        web_results = next((t["output"] for t in tool_log if t["name"] == "web_search"), None)

        return {
            "retrieval_chunks": chunks,
            "retrieval_used": True,
            "web_search_used": web_used,
            "web_search_results": web_results,
            "diagnosis": {**state["diagnosis"], "grounded_summary": result["content"], "tool_calls": tool_log},
        }

    def observe_node(state: AgentState) -> dict[str, Any]:
        payload = {
            "events": state["events"],
            "diagnosis": state["diagnosis"],
            "prior_plan": state.get("prior_plan"),
            "rubric": profile.rubric(),
        }
        result = llm.generate(
            system=profile.prompt_for("observe") + "\n\nRespond as a JSON object with keys: "
            "good_moments (array of strings), bad_moments (array of strings), "
            "progress_vs_prior_plan (string).",
            messages=[{"role": "user", "content": json.dumps(payload, default=str)}],
        )
        return {"observations": _parse_json_loosely(result["content"])}

    def correct_node(state: AgentState) -> dict[str, Any]:
        payload = {
            "diagnosis": state["diagnosis"],
            "observations": state["observations"],
            "prior_plan": state.get("prior_plan"),
        }
        result = llm.generate(
            system=profile.prompt_for("correct") + "\n\nRespond as a JSON object with keys: "
            "focus_areas (array of strings), drills (array of objects with "
            "title and description).",
            messages=[{"role": "user", "content": json.dumps(payload, default=str)}],
        )
        updated_plan = _parse_json_loosely(result["content"])
        drills = updated_plan.get("drills", [])
        return {"updated_plan": updated_plan, "drills": drills}

    graph = StateGraph(AgentState)
    graph.add_node("plan", plan_node)
    graph.add_node("act", act_node)
    graph.add_node("observe", observe_node)
    graph.add_node("correct", correct_node)
    graph.set_entry_point("plan")
    graph.add_edge("plan", "act")
    graph.add_edge("act", "observe")
    graph.add_edge("observe", "correct")
    graph.add_edge("correct", END)
    return graph.compile()


def _resolve_game_tool_executor(profile: GameProfile, tool_name: str):
    """Dynamically resolves a game-specific tool's executor function by
    convention (games/<game_id>/tools.py exposes a function with the same
    name as the tool). Keeps this file free of per-game imports."""
    import importlib

    module = importlib.import_module(f"app.games.{profile.game_id}.tools")
    return getattr(module, tool_name)
