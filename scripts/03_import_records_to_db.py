"""1일차 InferenceEvent 결과를 PostgreSQL에 저장합니다."""
from app.db import SessionLocal
from app.records import load_events
from app.repository import save_recorded_events


def main():
    events = load_events()
    with SessionLocal() as db:
        inserted, skipped = save_recorded_events(db, events)
    print(f'공통 이벤트 수: {len(events)}')
    print(f'DB에 새로 저장: {inserted}건')
    print(f'중복되어 건너뜀: {skipped}건')
    print('DB 이관 완료')


if __name__ == '__main__':
    main()