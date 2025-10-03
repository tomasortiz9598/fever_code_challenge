import os
import sys
from typing import Any

import sqlalchemy
from sqlalchemy.orm import Session, sessionmaker

from db.models import metadata_obj


def get_db_uri() -> str:
    if "pytest" in sys.modules:
        return "sqlite+pysqlite:///:memory:"
    return os.environ["DATABASE_URL"]


def get_db_session_proxy(
    postgres_url: str = get_db_uri(),
    create_engine: bool = False,
    echo: bool = False,
    pool_size: int | None = None,
    **kwargs: Any,
) -> Session:
    os.environ["SQLALCHEMY_WARN_20"] = "true"
    if pool_size:
        kwargs["pool_size"] = pool_size
        kwargs["max_overflow"] = 20
        kwargs["pool_recycle"] = 1800
        kwargs["pool_timeout"] = 30

    engine = sqlalchemy.create_engine(postgres_url, echo=echo, **kwargs)
    if create_engine:
        metadata_obj.create_all(bind=engine)
    session_maker = sessionmaker(bind=engine)
    return session_maker()
