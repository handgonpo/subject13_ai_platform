"""PostgreSQL에 3개 테이블을 처음 생성합니다."""
from sqlalchemy import inspect
from app.db import Base, engine
from app import models  # noqa: F401: 세 테이블을 Base에 등록합니다.


def main():
    Base.metadata.create_all(bind=engine)
    print('생성/확인된 테이블:', ', '.join(sorted(inspect(engine).get_table_names())))
    print('참고: create_all은 기존 테이블을 삭제하거나 컬럼 구조를 변경하지 않습니다.')


if __name__ == '__main__':
    main()