"""2일차: CRUD API 요청 JSON 규격."""
from typing import Literal

from pydantic import BaseModel, Field


class ManualEventCreate(BaseModel):
    task: Literal['inspection', 'action']
    input_ref: str = Field(min_length=1, max_length=300)
    predicted_label: str = Field(min_length=1)
    expected_label: str = Field(min_length=1)
    confidence: float | None = Field(default=None, ge=0, le=1)
    decision: Literal['OK', 'NG', 'UNKNOWN']
    reasons: list[str] = Field(default_factory=list)


class ManualEventUpdate(BaseModel):
    decision: Literal['OK', 'NG', 'UNKNOWN'] | None = None
    reasons: list[str] | None = None