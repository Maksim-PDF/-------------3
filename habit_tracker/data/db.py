import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from data.orm import Base

DEFAULT_URL = "postgresql+psycopg2://postgres:pasmaxK4@localhost:5432/habit_tracker"


def get_db_url() -> str:
    return os.getenv("HABIT_DB_URL", DEFAULT_URL)


def init_engine(url: str | None = None):
    """Создаёт engine и таблицы. Возвращает session_factory."""
    url = url or get_db_url()
    engine = create_engine(url, echo=False, pool_pre_ping=True, future=True)
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)