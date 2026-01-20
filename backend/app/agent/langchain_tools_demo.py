import json
from collections.abc import AsyncIterator
from typing import Any

from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, ToolMessage
from langchain.tools import tool
from langgraph.prebuilt import create_react_agent

from app.core.config import settings
from app.models.agent import ToolCallStep

API_BASE_URL = "https://api.siliconflow.cn/v1"
MODEL_NAME = "deepseek-ai/DeepSeek-V3.2"


@tool("multiply", description="Multiply two integers.")
def multiply(a: int, b: int) -> int:
    return a * b


@tool("add", description="Add two integers.")
def add(a: int, b: int) -> int:
    return a + b


@tool("divide", description="Divide two integers and return a float.")
def divide(a: int, b: int) -> float:
    return a / b


def build_model():
    if not settings.siliconflow_api_key:
        raise RuntimeError("SILICONFLOW_API_KEY is not set")

    return init_chat_model(
        MODEL_NAME,
        model_provider="openai",
        base_url=API_BASE_URL,
        api_key=settings.siliconflow_api_key,
        temperature=0,
        streaming=True,
    )


def build_agent():
    tools = [add, multiply, divide]
    model = build_model()
    return create_react_agent(model, tools)


def ensure_jsonable(value: Any):
    if value is None:
        return None
    if hasattr(value, "content"):
        return getattr(value, "content")
    try:
        json.dumps(value)
        return value
    except TypeError:
        return str(value)


async def stream_demo_events(prompt: str) -> AsyncIterator[dict[str, Any]]:
    agent = build_agent()
    tools_by_run_id: dict[str, dict[str, Any]] = {}

    async for event in agent.astream_events(
        {"messages": [HumanMessage(content=prompt)]},
        version="v2",
    ):
        event_type = event["event"]

        if event_type == "on_chat_model_stream":
            chunk = event["data"].get("chunk")
            token = getattr(chunk, "content", None)
            if token:
                yield {"type": "message", "content": token}
            continue

        if event_type == "on_tool_start":
            run_id = event["run_id"]
            payload = {
                "id": run_id,
                "name": event.get("name") or "tool",
                "args": ensure_jsonable(event["data"].get("input", {})),
                "result": None,
                "status": "started",
            }
            tools_by_run_id[run_id] = payload
            yield {"type": "tool", **payload}
            continue

        if event_type == "on_tool_end":
            run_id = event["run_id"]
            payload = tools_by_run_id.get(
                run_id,
                {
                    "id": run_id,
                    "name": event.get("name") or "tool",
                    "args": {},
                },
            )
            payload["result"] = ensure_jsonable(event["data"].get("output"))
            payload["status"] = "completed"
            yield {"type": "tool", **payload}
            continue

        if event_type == "on_tool_error":
            run_id = event["run_id"]
            payload = tools_by_run_id.get(
                run_id,
                {
                    "id": run_id,
                    "name": event.get("name") or "tool",
                    "args": {},
                },
            )
            payload["result"] = ensure_jsonable(
                event["data"].get("error", "Tool error")
            )
            payload["status"] = "error"
            yield {"type": "tool", **payload}


def run_demo(prompt: str = "Add 3 and 4.") -> tuple[str, list[ToolCallStep]]:
    agent = build_agent()
    result = agent.invoke({"messages": [HumanMessage(content=prompt)]})
    collected_steps: list[ToolCallStep] = []
    steps_by_id: dict[str, ToolCallStep] = {}

    for message in result["messages"]:
        tool_calls = getattr(message, "tool_calls", None)
        if tool_calls:
            for call in tool_calls:
                step = ToolCallStep(
                    name=call["name"],
                    args=call.get("args", {}),
                )
                collected_steps.append(step)
                call_id = call.get("id")
                if call_id:
                    steps_by_id[call_id] = step
        if isinstance(message, ToolMessage):
            step = steps_by_id.get(message.tool_call_id)
            if step:
                step.result = message.content

    final_message = result["messages"][-1]
    return getattr(final_message, "content", str(final_message)), collected_steps


if __name__ == "__main__":
    print(run_demo())
