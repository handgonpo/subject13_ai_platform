from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class InferenceEvent(BaseModel):
    """교과 9·10 과거 결과를 공통 형식으로 표현합니다."""

    event_id: str
    task: Literal["inspection", "action"]
    source_mode: Literal["recorded_result", "manual_entry"] = "recorded_result"
    source_project: str
    source_path: str
    recorded_at: datetime
    input_ref: str
    processor_id: str
    processor_version: str | None = None
    predicted_label: str | None = None
    expected_label: str | None = None
    confidence: float | None = Field(default=None, ge=0.0, le=1.0)
    decision: Literal["OK", "NG", "UNKNOWN"]
    reasons: list[str] = Field(default_factory=list)
    details: dict[str, Any] = Field(default_factory=dict)