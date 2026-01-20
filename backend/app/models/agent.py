from pydantic import BaseModel


class AgentDemoRequest(BaseModel):
    prompt: str = "Add 3 and 4."


class ToolCallStep(BaseModel):
    name: str
    args: dict[str, int | float | str | bool]
    result: str | None = None


class AgentDemoResponse(BaseModel):
    result: str
    steps: list[ToolCallStep] = []
