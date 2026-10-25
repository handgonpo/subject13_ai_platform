"""2일차: DB 접속 설정과 SQLAlchemy Session."""
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import DeclarativeBase, sessionmaker

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / '.env')


def get_database_url():
    """수업에서는 PostgreSQL, 자동 테스트에서는 별도 SQLite DB 사용 가능."""
    override = os.getenv('DATABASE_URL')
    if override:
        return override
    return URL.create(
        'postgresql+psycopg',
        username=os.getenv('DB_USER', 'subject13_user'),
        password=os.getenv('DB_PASSWORD', ''),
        host=os.getenv('DB_HOST', '127.0.0.1'),
        port=int(os.getenv('DB_PORT', '5432')),
        database=os.getenv('DB_NAME', 'subject13_platform'),
    )


engine = create_engine(get_database_url(), pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    with SessionLocal() as session:
        yield session