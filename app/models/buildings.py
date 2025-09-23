from typing import TYPE_CHECKING, List

from geoalchemy2 import Geometry
from sqlalchemy import VARCHAR, Computed, Float, Index, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


if TYPE_CHECKING:
    from app.models.organizations import Organization


class Building(Base, TimestampMixin):
    __tablename__ = "building"
    __table_args__ = (
        Index("ix_buildings_lat_lon", "latitude", "longitude"),
        # Index(
        #     'sidx__building__geom',
        #     'geom',
        #     postgresql_ops={},
        #     postgresql_using="gist",
        # ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    address: Mapped[str] = mapped_column(VARCHAR(255), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    geom = mapped_column(
        Geometry(geometry_type="POINT", srid=4326),
        Computed(
            "ST_SetSRID(ST_MakePoint(longitude, latitude), 4326)", persisted=True
        ),
    )

    organizations: Mapped[List["Organization"]] = relationship(
        "Organization", back_populates="building"
    )
