"""
교과 13 · 2일차 PostgreSQL 데이터 저장

1일차에 준비한 교과 9·10의 공통 검사 결과를
PostgreSQL의 세 테이블에 중복 없이 저장합니다.
"""


# ============================================================
# [1] 데이터베이스 저장에 필요한 라이브러리 가져오기
# ORM 테이블과 1일차 공통 이벤트 자료형을 사용합니다.
# ============================================================

from datetime import timezone

# SQLAlchemy 데이터 조회 도구
from sqlalchemy import select

# DB에서 데이터를 저장하고 조회할 때 사용하는 Session
from sqlalchemy.orm import Session

# 앞에서 정의한 ORM 테이블 3개
from app.models import AIModel, CameraSource, InferenceEventRow

# 1일차에 만든 공통 검사 결과 자료형
from app.schemas import InferenceEvent


# ============================================================
# [2] 입력 출처를 찾거나 새로 등록하기
# camera_sources 테이블에서 입력 출처를 확인합니다.
# ============================================================

def get_or_create_source(db: Session, task: str) -> CameraSource:

    # 검사 종류에 따라 입력 출처의 고유값 만들기
    source_key = f'{task}-recorded-files'

    # DB에 이미 등록된 입력 출처가 있는지 조회
    source = db.scalar(
        select(CameraSource).where(
            CameraSource.source_key == source_key
        )
    )

    # 등록된 입력 출처가 없다면 새로 생성
    if source is None:

        source = CameraSource(
            source_key=source_key,

            # inspection은 교과 9 이미지, action은 교과 10 영상
            name='교과 9 저장 이미지'
            if task == 'inspection'
            else '교과 10 저장 영상',

            source_type='image_file'
            if task == 'inspection'
            else 'video_file',
        )

        # Session에 새로운 입력 출처 추가
        db.add(source)

        # DB에 INSERT를 반영하여 id를 확보
        # 아직 최종 저장(commit)은 하지 않음
        db.flush()

    # 기존 출처 또는 새로 등록한 출처 반환
    return source


# ============================================================
# [3] AI 처리 모듈을 찾거나 새로 등록하기
# ai_models 테이블에서 사용한 처리 모듈을 확인합니다.
# ============================================================

def get_or_create_model(
    db: Session,
    event: InferenceEvent
) -> AIModel:

    # 처리 모듈 이름과 버전으로 고유 식별값 만들기
    # 실제 AI 모델 파일을 저장하는 것은 아닙니다.
    model_key = (
        f'{event.processor_id}::'
        f'{event.processor_version or "version-not-recorded"}'
    )

    # DB에 이미 등록된 처리 모듈이 있는지 조회
    model = db.scalar(
        select(AIModel).where(
            AIModel.model_key == model_key
        )
    )

    # 등록된 처리 모듈이 없다면 새로 생성
    if model is None:

        model = AIModel(
            model_key=model_key,
            processor_id=event.processor_id,
            version=event.processor_version,
        )

        # Session에 새로운 처리 모듈 추가
        db.add(model)

        # DB에 INSERT를 반영하여 id 확보
        # 아직 최종 저장(commit)은 하지 않음
        db.flush()

    # 기존 모듈 또는 새로 등록한 모듈 반환
    return model


# ============================================================
# [4] 검사 결과의 중복 여부 확인하기
# event_id가 이미 있으면 건너뛰고, 새 결과만 처리합니다.
# ============================================================

def save_recorded_events(
    db: Session,
    events: list[InferenceEvent]
) -> tuple[int, int]:

    """검사 결과를 중복 없이 저장하고 저장·중복 건수를 반환합니다."""

    # 새로 저장한 건수와 중복 건수를 0으로 시작
    inserted, skipped = 0, 0

    try:
        # 1일차 공통 검사 결과를 한 건씩 확인
        for event in events:

            # 같은 event_id가 이미 DB에 있는지 조회
            previous = db.scalar(
                select(InferenceEventRow.id).where(
                    InferenceEventRow.event_id == event.event_id
                )
            )

            # 이미 저장된 검사 결과이면 건너뛰기
            if previous is not None:
                skipped += 1
                continue


            # =================================================
            # [5] 새로운 검사 결과를 세 테이블에 연결하여 저장
            # 입력 출처와 AI 모듈의 id를 FK로 사용합니다.
            # =================================================

            # 검사 결과의 입력 출처 확인 또는 등록
            source = get_or_create_source(db, event.task)

            # 검사 결과의 AI 처리 모듈 확인 또는 등록
            model = get_or_create_model(db, event)

            # 원본 검사 시간 가져오기
            stamp = event.recorded_at

            # 원본 시간에 시간대 정보가 있는 경우에만 UTC 변환
            utc = (
                stamp.astimezone(timezone.utc)
                if stamp.tzinfo is not None
                and stamp.utcoffset() is not None
                else None
            )

            # 실제 검사 결과를 inference_events에 추가
            db.add(
                InferenceEventRow(

                    # 검사 결과 고유 식별값
                    event_id=event.event_id,

                    # 다른 두 테이블을 연결하는 외래키(FK)
                    source_id=source.id,
                    model_id=model.id,

                    # 검사 종류와 원본 정보
                    task=event.task,
                    source_mode=event.source_mode,
                    source_project=event.source_project,
                    source_path=event.source_path,

                    # 검사 시간
                    recorded_at_raw=stamp.isoformat(),
                    recorded_at_utc=utc,

                    # 검사한 이미지 또는 영상 참조
                    input_ref=event.input_ref,

                    # 예측값과 기대 결과
                    predicted_label=event.predicted_label,
                    expected_label=event.expected_label,

                    # 신뢰도와 최종 판정
                    confidence=event.confidence,
                    decision=event.decision,

                    # 판정 이유와 추가 정보
                    reasons=list(event.reasons),
                    details=dict(event.details),
                )
            )

            # DB에 INSERT를 반영하지만 아직 최종 확정하지 않음
            db.flush()

            # 새로 저장한 건수 1 증가
            inserted += 1


        # ====================================================
        # [6] 데이터 저장을 확정하고 결과 반환하기
        # 정상 완료 시 commit, 오류 발생 시 rollback 처리
        # ====================================================

        # 모든 검사 결과가 정상 처리되면 DB에 최종 저장
        db.commit()

        # 새로 저장한 건수, 중복되어 건너뛴 건수 반환
        return inserted, skipped

    except Exception:

        # 오류가 나면 현재 저장 작업을 취소
        db.rollback()

        # 오류를 호출한 코드에 다시 전달
        raise


# ============================================================
# [7] DB에 저장된 검사 결과를 공통 이벤트 형식으로 변환
# PostgreSQL의 한 행을 1일차 InferenceEvent 형식으로 반환
# ============================================================

def row_to_event(row: InferenceEventRow) -> InferenceEvent:

    # DB에서 읽은 내용을 1일차 공통 JSON 구조로 변환
    return InferenceEvent(

        event_id=row.event_id,
        task=row.task,

        source_mode=row.source_mode,
        source_project=row.source_project,
        source_path=row.source_path,

        # DB에 보존한 원본 검사 시간 사용
        recorded_at=row.recorded_at_raw,

        input_ref=row.input_ref,

        # 연결된 ai_models 테이블에서 모듈 정보 가져오기
        processor_id=row.model.processor_id,
        processor_version=row.model.version,

        predicted_label=row.predicted_label,
        expected_label=row.expected_label,
        confidence=row.confidence,
        decision=row.decision,

        reasons=row.reasons,
        details=row.details,
    )