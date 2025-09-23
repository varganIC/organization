from typing import TYPE_CHECKING, List

from sqlalchemy import VARCHAR, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


if TYPE_CHECKING:
    from app.models.activities import Activity
    from app.models.buildings import Building


class Organization(Base, TimestampMixin):
    __tablename__ = "organization"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(VARCHAR(255), nullable=False, index=True)
    building_id: Mapped[int] = mapped_column(
        ForeignKey("building.id", ondelete="SET NULL"), nullable=False
    )

    building: Mapped["Building"] = relationship(
        "Building", back_populates="organizations"
    )
    phones: Mapped[List["OrganizationPhone"]] = relationship(
        "OrganizationPhone", back_populates="organization"
    )

    activities: Mapped[List["Activity"]] = relationship(
        "Activity",
        secondary="organization_activity",
        back_populates="organizations",
    )


class OrganizationPhone(Base):
    __tablename__ = "organization_phone"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    organization_id: Mapped[int] = mapped_column(
        ForeignKey("organization.id", ondelete="CASCADE"), nullable=False
    )
    phone: Mapped[str] = mapped_column(VARCHAR(32), nullable=False, index=True)

    organization: Mapped["Organization"] = relationship(
        "Organization", back_populates="phones"
    )


class OrganizationActivity(Base):
    __tablename__ = "organization_activity"

    organization_id: Mapped[int] = mapped_column(
        ForeignKey("organization.id", ondelete="CASCADE"),
        primary_key=True,
        index=True,
    )
    activity_id: Mapped[int] = mapped_column(
        ForeignKey("activity.id", ondelete="CASCADE"), primary_key=True, index=True
    )
