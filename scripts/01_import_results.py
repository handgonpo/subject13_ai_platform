"""교과 9·10에서 이미 저장한 실제 결과를 교과 13으로 가져옵니다."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOME = Path.home()

# 기존 교과의 프로젝트 위치가 다르면 다음 두 경로만 수정합니다.
SUBJECT9 = HOME / "ai_vision" / "subject9_machinevision"
SUBJECT10 = HOME / "ai_vision" / "subject10_pose_action"

# 이전 실습 결과가 없는 경우 제공받은 보충 자료의 위치입니다.
PROVIDED9 = ROOT / "handoff" / "provided" / "subject9"
PROVIDED10 = ROOT / "handoff" / "provided" / "subject10"
OUTPUT = ROOT / "handoff" / "records"

HISTORY = Path("reports/day10/service_history.json")
JOB_RESULTS = "reports/day10/web/jobs/*/result.json"


def choose_history() -> tuple[Path, Path]:
    for project in (SUBJECT9, PROVIDED9):
        path = project / HISTORY
        if path.is_file():
            return project, path
    raise FileNotFoundError(
        "교과 9 검사 기록을 찾을 수 없습니다. "
        "기존 프로젝트의 reports/day10/service_history.json을 확인하거나 "
        "handoff/provided/subject9/에 같은 경로로 배치하세요."
    )


def choose_jobs() -> tuple[Path, list[Path]]:
    for project in (SUBJECT10, PROVIDED10):
        found = sorted(project.glob(JOB_RESULTS))
        if found:
            return project, found
    raise FileNotFoundError(
        "교과 10의 jobs/*/result.json을 찾을 수 없습니다. "
        "기존 프로젝트 경로 또는 handoff/provided/subject10/을 확인하세요."
    )


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def main() -> None:
    origin9, history_path = choose_history()
    origin10, job_files = choose_jobs()
    inspection = read_json(history_path)
    if not isinstance(inspection, list) or not inspection:
        raise ValueError("교과 9의 service_history.json은 1건 이상의 JSON 배열이어야 합니다.")

    actions = []
    for path in job_files:
        result = read_json(path)
        if not isinstance(result, dict) or not result.get("job_id"):
            raise ValueError(f"교과 10 결과에 job_id가 없습니다: {path}")
        actions.append(
            {"source_path": path.relative_to(origin10).as_posix(), "result": result}
        )

    if not all(isinstance(row, dict) and row.get("request_id") for row in inspection):
        raise ValueError("교과 9 검사 기록에 request_id가 없는 항목이 있습니다.")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "inspection_history.json").write_text(
        json.dumps(inspection, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (OUTPUT / "action_jobs.json").write_text(
        json.dumps(actions, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"교과 9 OCR 기록: {len(inspection)}건")
    print(f"교과 10 Action 기록: {len(actions)}건")
    print("완료: handoff/records/inspection_history.json, action_jobs.json")
    print("참고: 저장된 결과를 읽었으며 AI 모델을 새로 실행하지 않았습니다.")


if __name__ == "__main__":
    main()