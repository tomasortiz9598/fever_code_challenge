from functools import lru_cache
from typing import Generator

from fastapi_utils.session import FastAPISessionMaker
from sqlalchemy.orm import Session

from db.db_session_creator import get_db_session_proxy, get_db_uri
from db.models import metadata_obj


def get_db() -> Generator[Session, None, None]:
    session = get_db_session_proxy(pool_size=10)
    try:
        yield session
    finally:
        session.close()


def start_db() -> None:
    engine = FastAPISessionMaker(get_db_uri()).cached_engine
    metadata_obj.create_all(bind=engine)
