from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse

from app.records import ACTION_FILE, INSPECTION_FILE, load_events
from app.schemas import InferenceEvent

# 2일차 PostgreSQL API를 가져옵니다.
from app.db_api import router as db_router


app = FastAPI(title="교과 13 공통 AI 플랫폼", version="0.1.0")
INDEX_PAGE = Path(__file__).resolve().parents[1] / "web" / "index.html"


def ready_events() -> list[InferenceEvent]:
    try:
        return load_events()
    except (FileNotFoundError, ValueError, KeyError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/")
def home():
    return FileResponse(INDEX_PAGE)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "mode": "recorded_result",
        "data_ready": INSPECTION_FILE.is_file() and ACTION_FILE.is_file(),
    }


@app.get("/api/v1/events", response_model=list[InferenceEvent])
def get_events(
    task: Literal["inspection", "action"] | None = None,
    limit: int = Query(default=30, ge=1, le=100),
):
    events = ready_events()
    if task is not None:
        events = [event for event in events if event.task == task]
    return events[:limit]


@app.get("/api/v1/summary")
def get_summary():
    events = ready_events()
    return {
        "total": len(events),
        "by_task": {
            name: sum(event.task == name for event in events)
            for name in ("inspection", "action")
        },
        "by_decision": {
            name: sum(event.decision == name for event in events)
            for name in ("OK", "NG", "UNKNOWN")
        },
        "mode": "recorded_result",
    }


@app.get("/api/v1/events/{event_id}", response_model=InferenceEvent)
def get_event(event_id: str):
    for event in ready_events():
        if event.event_id == event_id:
            return event
    raise HTTPException(status_code=404, detail="이벤트를 찾을 수 없습니다.")


# ② 기존 main.py의 맨 아래에 DB Router 등록
app.include_router(db_router)