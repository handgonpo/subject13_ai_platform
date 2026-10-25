import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from app.records import ACTION_FILE, INSPECTION_FILE, action_to_event, inspection_to_event, load_events

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["data_ready"] is True


def test_imported_results_match_source_counts():
    original_inspections = json.loads(INSPECTION_FILE.read_text(encoding="utf-8"))
    original_actions = json.loads(ACTION_FILE.read_text(encoding="utf-8"))
    events = load_events()
    assert original_inspections and original_actions
    assert sum(event.task == "inspection" for event in events) == len(original_inspections)
    assert sum(event.task == "action" for event in events) == len(original_actions)


def test_inspection_confidence_is_not_invented():
    data = client.get("/api/v1/events?task=inspection").json()
    assert data and all(row["confidence"] is None for row in data)


def test_inspection_keeps_original_ng_reason():
    sample = {
        "request_id": "practice-01", "inspected_at": "2026-09-15T18:00:00",
        "file_name": "product.png", "inspection_module": "day06_ocr",
        "rule_version": "day06-ocr-v1.0", "service_version": "v1",
        "measurements": {
            "ocr_text": "1234567890123", "expected_text": "1234567890124",
            "pattern_ok": True, "expected_match": False,
        },
        "final_decision": "NG", "reasons": ["NG_EXPECTED_MISMATCH"],
    }
    event = inspection_to_event(sample)
    assert event.decision == "NG" and event.confidence is None
    assert "NG_EXPECTED_MISMATCH" in event.reasons


def test_action_no_prediction_means_unknown():
    sample = {
        "source_path": "reports/day10/web/jobs/test/result.json",
        "result": {
            "job_id": "test", "created_at": "2026-09-24T15:00:00+09:00",
            "source_file": "demo.mp4", "detected_action": "NO_PREDICTION",
            "expected_action": "wave", "final_match": False,
            "latest_confidence": None, "metrics": {}, "runtime": {},
        },
    }
    assert action_to_event(sample).decision == "UNKNOWN"


def test_action_mismatch_not_equated_with_safety_risk():
    sample = {
        "source_path": "reports/day10/web/jobs/test/result.json",
        "result": {
            "job_id": "test", "created_at": "2026-09-24T15:00:00+09:00",
            "source_file": "demo.mp4", "detected_action": "sit_stand",
            "expected_action": "wave", "final_match": False,
            "latest_confidence": 0.8, "metrics": {}, "runtime": {},
        },
    }
    event = action_to_event(sample)
    assert event.decision == "NG"
    assert "기대 동작" in event.reasons[0]


def test_summary_matches_events():
    response = client.get("/api/v1/summary")
    result = response.json()
    events = load_events()
    assert result["total"] == len(events)
    for decision in ("OK", "NG", "UNKNOWN"):
        assert result["by_decision"][decision] == sum(x.decision == decision for x in events)


def test_filter_by_task():
    response = client.get("/api/v1/events?task=action")
    assert response.status_code == 200
    assert response.json() and all(x["task"] == "action" for x in response.json())


def test_get_event_by_id():
    event_id = load_events()[0].event_id
    response = client.get(f"/api/v1/events/{event_id}")
    assert response.status_code == 200 and response.json()["event_id"] == event_id


def test_missing_event_is_404():
    assert client.get("/api/v1/events/not-a-real-id").status_code == 404


def test_invalid_task_is_422():
    assert client.get("/api/v1/events?task=wrong").status_code == 422


def test_web_page():
    result = client.get("/")
    assert result.status_code == 200 and "교과 13" in result.text