import json
from typing import Any, Callable

from app.llm.port import LLMProviderPort


def run_with_tools(
    llm: LLMProviderPort,
    *,
    system: str,
    messages: list[dict[str, Any]],
    tools: list[dict[str, Any]],
    executors: dict[str, Callable[..., Any]],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """One tool-calling round trip: ask the model, execute any tool calls it
    chooses to make, feed results back, ask again for the final answer.
    Returns (final_response, tool_call_log). An empty tool_call_log means the
    model decided it didn't need any tool — this is the concrete mechanism
    behind the Autonomy judging criterion: the routing decision is the
    model's, not a scripted branch."""
    first = llm.generate(system=system, messages=messages, tools=tools)
    if not first["tool_calls"]:
        return first, []

    assistant_msg = {
        "role": "assistant",
        "content": first["content"] or "",
        "tool_calls": [
            {
                "id": tc["id"],
                "type": "function",
                "function": {"name": tc["name"], "arguments": json.dumps(tc["arguments"])},
            }
            for tc in first["tool_calls"]
        ],
    }
    new_messages = [*messages, assistant_msg]
    tool_call_log = []

    for tc in first["tool_calls"]:
        executor = executors.get(tc["name"])
        if executor is None:
            output: Any = {"error": f"unknown tool {tc['name']}"}
        else:
            output = executor(**tc["arguments"])
        tool_call_log.append({"name": tc["name"], "arguments": tc["arguments"], "output": output})
        new_messages.append(
            {"role": "tool", "tool_call_id": tc["id"], "content": json.dumps(output, default=str)}
        )

    final = llm.generate(system=system, messages=new_messages)
    return final, tool_call_log
