"""2일차: PostgreSQL 기록 조회와 교육용 CRUD API."""
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.responses import FileResponse
from sqlalchemy import func, select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, selectinload

from app.db import get_db
from app.db_schemas import ManualEventCreate, ManualEventUpdate
from app.models import AIModel, CameraSource, InferenceEventRow
from app.repository import row_to_event
from app.schemas import InferenceEvent

router = APIRouter()
DB_PAGE = Path(__file__).resolve().parents[1] / 'web' / 'db.html'


def event_query():
    return select(InferenceEventRow).options(
        selectinload(InferenceEventRow.source), selectinload(InferenceEventRow.model)
    )


def find_event(db: Session, event_id: str) -> InferenceEventRow:
    item = db.scalar(event_query().where(InferenceEventRow.event_id == event_id))
    if item is None:
        raise HTTPException(status_code=404, detail='기록을 찾을 수 없습니다.')
    return item


def require_manual(item: InferenceEventRow) -> None:
    if item.source_mode != 'manual_entry':
        raise HTTPException(status_code=403, detail='기존 AI 원본 기록은 수정·삭제할 수 없습니다.')


@router.get('/db')
def db_page():
    return FileResponse(DB_PAGE)


@router.get('/api/v1/db/health')
def db_health(db: Session = Depends(get_db)):
    try:
        db.execute(text('SELECT 1'))
    except SQLAlchemyError as error:
        raise HTTPException(status_code=503, detail='DB 연결을 확인하세요.') from error
    return {'status': 'ok', 'database': 'connected'}


@router.get('/api/v1/db/sources')
def list_sources(db: Session = Depends(get_db)):
    items = db.scalars(select(CameraSource).order_by(CameraSource.id)).all()
    return [{'id': x.id, 'source_key': x.source_key, 'name': x.name, 'source_type': x.source_type} for x in items]


@router.get('/api/v1/db/models')
def list_models(db: Session = Depends(get_db)):
    items = db.scalars(select(AIModel).order_by(AIModel.id)).all()
    return [{'id': x.id, 'processor_id': x.processor_id, 'version': x.version} for x in items]


@router.get('/api/v1/db/events', response_model=list[InferenceEvent])
def list_db_events(task: str | None = Query(default=None, pattern=r'^(inspection|action)$'),
                   limit: int = Query(default=100, ge=1, le=500), db: Session = Depends(get_db)):
    stmt = event_query()
    if task is not None:
        stmt = stmt.where(InferenceEventRow.task == task)
    stmt = stmt.order_by(InferenceEventRow.id.desc()).limit(limit)
    return [row_to_event(x) for x in db.scalars(stmt).all()]


@router.get('/api/v1/db/summary')
def db_summary(db: Session = Depends(get_db)):
    total = db.scalar(select(func.count()).select_from(InferenceEventRow)) or 0
    by_task = {name: (db.scalar(select(func.count()).select_from(InferenceEventRow).where(
        InferenceEventRow.task == name)) or 0) for name in ('inspection', 'action')}
    by_decision = {name: (db.scalar(select(func.count()).select_from(InferenceEventRow).where(
        InferenceEventRow.decision == name)) or 0) for name in ('OK', 'NG', 'UNKNOWN')}
    return {'total': total, 'by_task': by_task, 'by_decision': by_decision, 'mode': 'database'}


@router.get('/api/v1/db/events/{event_id}', response_model=InferenceEvent)
def get_db_event(event_id: str, db: Session = Depends(get_db)):
    return row_to_event(find_event(db, event_id))


@router.post('/api/v1/db/events', response_model=InferenceEvent, status_code=201)
def create_manual_event(payload: ManualEventCreate, db: Session = Depends(get_db)):
    """DB 동작을 배우는 수동 입력 예시입니다. AI가 새로 추론한 결과는 아닙니다."""
    source = db.scalar(select(CameraSource).where(CameraSource.source_key == 'day02-manual-source'))
    if source is None:
        source = CameraSource(source_key='day02-manual-source', name='2일차 수동 CRUD', source_type='manual_entry')
        db.add(source)
        db.flush()
    model = db.scalar(select(AIModel).where(AIModel.model_key == 'day02-manual-example'))
    if model is None:
        model = AIModel(model_key='day02-manual-example', processor_id='day02-manual-example', version=None)
        db.add(model)
        db.flush()
    stamp = datetime.now(timezone.utc)
    item = InferenceEventRow(
        event_id='manual:' + str(uuid4()), source_id=source.id, model_id=model.id,
        task=payload.task, source_mode='manual_entry', source_project='subject13_ai_platform',
        source_path='manual_crud_api', recorded_at_raw=stamp.isoformat(), recorded_at_utc=stamp,
        input_ref=payload.input_ref, predicted_label=payload.predicted_label,
        expected_label=payload.expected_label, confidence=payload.confidence,
        decision=payload.decision, reasons=list(payload.reasons), details={'note': '교육용 수동 CRUD 데이터'},
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return row_to_event(find_event(db, item.event_id))


@router.patch('/api/v1/db/events/{event_id}', response_model=InferenceEvent)
def update_manual_event(event_id: str, payload: ManualEventUpdate, db: Session = Depends(get_db)):
    item = find_event(db, event_id)
    require_manual(item)
    changes = payload.model_dump(exclude_unset=True)
    if not changes or any(value is None for value in changes.values()):
        raise HTTPException(status_code=422, detail='수정할 decision 또는 reasons 값을 입력하세요.')
    for key, value in changes.items():
        setattr(item, key, value)
    db.commit()
    return row_to_event(find_event(db, event_id))


@router.delete('/api/v1/db/events/{event_id}', status_code=204)
def delete_manual_event(event_id: str, db: Session = Depends(get_db)):
    item = find_event(db, event_id)
    require_manual(item)
    db.delete(item)
    db.commit()
    return Response(status_code=204)