# from sqlalchemy import Integer, VARCHAR, Index, UniqueConstraint, ForeignKey
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql.sqltypes import INTEGER, VARCHAR

from app.models.base import Base, TimestampMixin


if TYPE_CHECKING:
    from app.models.organizations import Organization


class Activity(Base, TimestampMixin):
    __tablename__ = "activity"
    __table_args__ = (
        UniqueConstraint("parent_id", "name", name="uq_activity_siblings_name"),
        CheckConstraint('level <= 3', name='level_le_3'),
    )

    id: Mapped[int] = mapped_column(INTEGER, primary_key=True)
    name: Mapped[str] = mapped_column(VARCHAR(120), nullable=False)
    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("activity.id", ondelete="SET NULL"), nullable=True, index=True
    )
    level: Mapped[int] = mapped_column(INTEGER, nullable=False, default=1)

    parent: Mapped[Optional["Activity"]] = relationship(
        "Activity", remote_side=[id], backref="children"
    )

    organizations: Mapped[List["Organization"]] = relationship(
        "Organization", secondary="organization_activity", back_populates="activities"
    )
