"""2일차: 별도 SQLite DB로 API와 DB 로직을 검증합니다.
수업에서 사용할 실제 DB는 PostgreSQL이며, SQLite는 테스트 격리용입니다.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db import Base, get_db
from app.main import app
from app.records import load_events
from app.repository import save_recorded_events


@pytest.fixture
def context(tmp_path):
    test_engine = create_engine(f'sqlite+pysqlite:///{tmp_path / "test.sqlite"}')
    Base.metadata.create_all(test_engine)
    Factory = sessionmaker(bind=test_engine, expire_on_commit=False)

    def override_db():
        with Factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_db
    try:
        with TestClient(app) as client:
            yield client, Factory
    finally:
        app.dependency_overrides.clear()
        test_engine.dispose()


def seed(factory):
    with factory() as session:
        return save_recorded_events(session, load_events())


def test_create_tables_and_health(context):
    client, factory = context
    assert client.get('/api/v1/db/health').json()['database'] == 'connected'
    assert client.get('/api/v1/db/summary').json()['total'] == 0


def test_first_import_and_duplicate_import(context):
    client, factory = context
    count = len(load_events())
    assert seed(factory) == (count, 0)
    assert seed(factory) == (0, count)
    assert client.get('/api/v1/db/summary').json()['total'] == count


def test_source_and_models_have_real_links(context):
    client, factory = context
    seed(factory)
    assert len(client.get('/api/v1/db/sources').json()) == 2
    assert len(client.get('/api/v1/db/models').json()) >= 2
    rows = client.get('/api/v1/db/events').json()
    assert len(rows) == len(load_events())


def test_null_confidence_and_unknown_preserved(context):
    client, factory = context
    seed(factory)
    inspections = client.get('/api/v1/db/events?task=inspection').json()
    actions = client.get('/api/v1/db/events?task=action').json()
    assert all(x['confidence'] is None for x in inspections)
    assert any(x['decision'] == 'UNKNOWN' for x in actions)
    assert all(x['source_mode'] == 'recorded_result' for x in inspections)


def test_crud_create_update_delete(context):
    client, factory = context
    seed(factory)
    data = {
        'task': 'inspection', 'input_ref': 'day02_example.png',
        'predicted_label': 'sample_ok', 'expected_label': 'sample_ok',
        'decision': 'OK', 'reasons': [], 'confidence': None,
    }
    created = client.post('/api/v1/db/events', json=data)
    assert created.status_code == 201, created.text
    event = created.json()
    assert event['source_mode'] == 'manual_entry'
    assert event['confidence'] is None
    event_id = event['event_id']
    assert client.get(f'/api/v1/db/events/{event_id}').status_code == 200
    updated = client.patch(f'/api/v1/db/events/{event_id}', json={
        'decision': 'NG', 'reasons': ['수동 실습에서 변경한 결과']
    })
    assert updated.status_code == 200
    assert updated.json()['decision'] == 'NG'
    assert client.delete(f'/api/v1/db/events/{event_id}').status_code == 204
    assert client.get(f'/api/v1/db/events/{event_id}').status_code == 404


def test_original_record_update_and_delete_forbidden(context):
    client, factory = context
    seed(factory)
    original = next(x for x in client.get('/api/v1/db/events').json() if x['source_mode'] == 'recorded_result')
    eid = original['event_id']
    assert client.patch(f'/api/v1/db/events/{eid}', json={'decision': 'NG'}).status_code == 403
    assert client.delete(f'/api/v1/db/events/{eid}').status_code == 403


def test_validation_and_unknown_id(context):
    client, factory = context
    assert client.get('/api/v1/db/events?task=unsupported').status_code == 422
    assert client.get('/api/v1/db/events/no-such-event').status_code == 404
    assert client.get('/db').status_code == 200
    assert client.post('/api/v1/db/events', json={
        'task': 'action', 'input_ref': 'test.mp4', 'predicted_label': 'wave',
        'expected_label': 'wave', 'decision': 'OK', 'confidence': 1.4
    }).status_code == 422