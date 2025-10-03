import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import Column, DateTime, MetaData
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Session, declarative_base
from sqlalchemy.sql import func


@dataclass
class FeverModel:
    id: uuid.UUID = field(default_factory=uuid.uuid4)
    created_time: datetime = field(default_factory=datetime.now(timezone.utc))
    updated_time: datetime = field(default_factory=datetime.now(timezone.utc))

    @classmethod
    def get_by_id(cls, id: uuid.UUID, session: Session) -> Optional["FeverModel"]:
        return session.query(cls).filter_by(id=id).one_or_none()


Base = declarative_base(cls=FeverModel)

metadata_obj = MetaData()


def AutoUUIDPrimaryKeyColumn() -> Column:
    return Column(
        "id",
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )


def CreatedTimeColumn() -> Column:
    return Column(
        name="created_time",
        type_=DateTime,
        nullable=False,
        server_default=func.now(),
        primary_key=False,
        index=False,
    )


def UpdatedTimeColumn() -> Column:
    return Column(
        name="updated_time",
        type_=DateTime,
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
        index=False,
    )


def fever_models() -> List[Column]:
    return [AutoUUIDPrimaryKeyColumn(), CreatedTimeColumn(), UpdatedTimeColumn()]
