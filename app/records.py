"""교과 9·10의 실제 저장 결과를 공통 이벤트로 변환합니다."""

import json
from pathlib import Path

from app.schemas import InferenceEvent

ROOT = Path(__file__).resolve().parents[1]
RECORDS = ROOT / "handoff" / "records"
INSPECTION_FILE = RECORDS / "inspection_history.json"
ACTION_FILE = RECORDS / "action_jobs.json"


def _read_json(path: Path):
    if not path.is_file():
        raise FileNotFoundError(
            f"필수 데이터가 없습니다: {path.name}. "
            "먼저 python scripts/01_import_results.py 를 실행하세요."
        )
    return json.loads(path.read_text(encoding="utf-8"))


def inspection_to_event(row: dict) -> InferenceEvent:
    """교과 9의 OCR 문자열 판정을 변경 없이 옮깁니다."""
    measurements = row["measurements"]
    return InferenceEvent(
        event_id="inspection:" + row["request_id"],
        task="inspection",
        source_project="subject9_openCV",
        source_path="reports/day10/service_history.json",
        recorded_at=row["inspected_at"],
        input_ref=row["file_name"],
        processor_id=row["inspection_module"],
        processor_version=row["rule_version"],
        predicted_label=measurements["ocr_text"],
        expected_label=measurements["expected_text"],
        confidence=None,  # 규칙 기반 OCR JSON에 확률 점수가 없습니다.
        decision=row["final_decision"],
        reasons=row["reasons"],
        details={
            "service_version": row["service_version"],
            "pattern_ok": measurements["pattern_ok"],
            "expected_match": measurements["expected_match"],
        },
    )


def action_to_event(item: dict) -> InferenceEvent:
    """UNKNOWN/NO_PREDICTION을 단순 NG로 잘못 해석하지 않습니다."""
    row = item["result"]
    detected = row.get("detected_action")
    final_match = row.get("final_match")

    if detected in (None, "", "UNKNOWN", "NO_PREDICTION"):
        decision = "UNKNOWN"
        reasons = ["동작을 확정하지 못했습니다."]
    elif final_match is True:
        decision = "OK"
        reasons = []
    elif final_match is False:
        decision = "NG"
        reasons = ["예측한 동작이 기대 동작과 다릅니다."]
    else:
        decision = "UNKNOWN"
        reasons = ["최종 비교 결과가 기록되지 않았습니다."]

    return InferenceEvent(
        event_id="action:" + row["job_id"],
        task="action",
        source_project="subject10_pose_action",
        source_path=item["source_path"],
        recorded_at=row["created_at"],
        input_ref=row["source_file"],
        processor_id="pose_action_pipeline",
        processor_version=None,  # 원본 결과 JSON에 버전 값이 없습니다.
        predicted_label=detected,
        expected_label=row.get("expected_action"),
        confidence=row.get("latest_confidence"),
        decision=decision,
        reasons=reasons,
        details={
            "final_match": final_match,
            "metrics": row.get("metrics", {}),
            "runtime": row.get("runtime", {}),
        },
    )


def load_events() -> list[InferenceEvent]:
    inspections = _read_json(INSPECTION_FILE)
    actions = _read_json(ACTION_FILE)
    events = [inspection_to_event(row) for row in inspections]
    events.extend(action_to_event(item) for item in actions)
    # 기존 OCR 데이터의 기록 시각에는 시간대 정보가 없으므로
    # UTC로 임의 변환하지 않고 원본의 시각을 그대로 보존합니다.
    events.sort(
        key=lambda event: event.recorded_at.strftime("%Y-%m-%dT%H:%M:%S"),
        reverse=True,
    )
    return events