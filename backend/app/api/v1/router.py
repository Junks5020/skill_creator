import json

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.agent.langchain_tools_demo import stream_demo_events
from app.api.v1 import (
    configurations,
    packages,
    projects,
    scraping_jobs,
    skills,
    workflow,
)
from app.models.agent import AgentDemoRequest
from app.models.health import HealthResponse

router = APIRouter()

# Include all routers
router.include_router(projects.router)
router.include_router(configurations.router)
router.include_router(scraping_jobs.router)
router.include_router(skills.router)
router.include_router(packages.router)
router.include_router(workflow.router)


@router.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(status="ok", version="0.1.0")


@router.post("/agent/demo")
async def agent_demo(payload: AgentDemoRequest):
    async def stream_events():
        def emit(event: str, data: dict):
            return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"

        yield emit("start", {"status": "running"})
        try:
            async for event in stream_demo_events(prompt=payload.prompt):
                if event["type"] == "message":
                    yield emit("message", {"content": event["content"]})
                elif event["type"] == "tool":
                    yield emit(
                        "tool",
                        {
                            "id": event.get("id"),
                            "name": event.get("name"),
                            "args": event.get("args", {}),
                            "result": event.get("result"),
                            "status": event.get("status"),
                        },
                    )
        except Exception as exc:
            yield emit("error", {"message": str(exc)})
            yield emit("done", {"status": "failed"})
            return

        yield emit("done", {"status": "completed"})

    return StreamingResponse(
        stream_events(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
