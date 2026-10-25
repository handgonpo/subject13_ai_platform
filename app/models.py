"""2일차: 입력 출처, 추론 모듈, 추론 이벤트의 테이블 구조."""
from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base

# PostgreSQL에서는 JSONB, SQLite 테스트에서는 일반 JSON 형식을 사용합니다.
JSON_DOCUMENT = JSON().with_variant(JSONB(), 'postgresql')


class CameraSource(Base):
    __tablename__ = 'camera_sources'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_key: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    source_type: Mapped[str] = mapped_column(String(30), nullable=False)
    events: Mapped[list['InferenceEventRow']] = relationship(back_populates='source')


class AIModel(Base):
    __tablename__ = 'ai_models'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    model_key: Mapped[str] = mapped_column(String(220), unique=True, nullable=False)
    processor_id: Mapped[str] = mapped_column(String(150), nullable=False)
    version: Mapped[str | None] = mapped_column(String(100))
    events: Mapped[list['InferenceEventRow']] = relationship(back_populates='model')


class InferenceEventRow(Base):
    __tablename__ = 'inference_events'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    event_id: Mapped[str] = mapped_column(String(140), unique=True, index=True, nullable=False)
    source_id: Mapped[int] = mapped_column(ForeignKey('camera_sources.id'), nullable=False)
    model_id: Mapped[int] = mapped_column(ForeignKey('ai_models.id'), nullable=False)
    task: Mapped[str] = mapped_column(String(20), nullable=False)
    source_mode: Mapped[str] = mapped_column(String(30), nullable=False)
    source_project: Mapped[str] = mapped_column(String(100), nullable=False)
    source_path: Mapped[str] = mapped_column(Text, nullable=False)
    recorded_at_raw: Mapped[str] = mapped_column(String(48), nullable=False)
    recorded_at_utc: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    input_ref: Mapped[str] = mapped_column(Text, nullable=False)
    predicted_label: Mapped[str | None] = mapped_column(Text)
    expected_label: Mapped[str | None] = mapped_column(Text)
    confidence: Mapped[float | None] = mapped_column(Float)
    decision: Mapped[str] = mapped_column(String(10), nullable=False)
    reasons: Mapped[list[str]] = mapped_column(JSON_DOCUMENT, nullable=False)
    details: Mapped[dict[str, Any]] = mapped_column(JSON_DOCUMENT, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    source: Mapped[CameraSource] = relationship(back_populates='events')
    model: Mapped[AIModel] = relationship(back_populates='events')