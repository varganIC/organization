from typing import Iterable

from geoalchemy2 import Geography
from geoalchemy2.shape import from_shape
from shapely import Point
from sqlalchemy import cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import contains_eager, joinedload, selectinload

from app.models import Activity, Organization, OrganizationActivity
from app.models.buildings import Building
from app.schemas.geojson.features import Feature


async def get_organization(db: AsyncSession, org_id: int) -> Organization | None:
    return (
        (
            await db.execute(
                select(Organization)
                .options(
                    joinedload(Organization.building),
                    selectinload(Organization.activities),
                    selectinload(Organization.phones),
                )
                .where(Organization.id == org_id)
            )
        )
        .scalars()
        .first()
    )


async def get_organizations_all(
    db: AsyncSession, limit: int = 100, offset: int = 0
) -> Iterable[Organization]:
    return (
        (
            await db.execute(
                select(Organization)
                .options(
                    joinedload(Organization.building),
                    selectinload(Organization.activities),
                    selectinload(Organization.phones),
                )
                .limit(limit)
                .offset(offset)
            )
        )
        .scalars()
        .all()
    )


async def list_orgs_by_geojson(
    db: AsyncSession, feature: Feature, limit: int = 100, offset: int = 0
) -> Iterable[Organization]:
    if feature.geometry.type != 'Point':
        raise ValueError("Поддерживается только тип Point")

    lat, lon = feature.geometry.coordinates
    point = from_shape(Point(lon, lat), srid=4326)

    stmt = (
        select(Organization)
        .join(Building)
        .options(
            contains_eager(Organization.building),
            selectinload(Organization.activities),
            selectinload(Organization.phones),
        )
    )
    radius = feature.properties.radius
    bbox_w = feature.properties.bbox_width
    bbox_h = feature.properties.bbox_height

    if radius is not None and radius > 0:
        stmt = stmt.where(
            func.ST_DWithin(
                cast(Building.geom, Geography), cast(point, Geography), radius
            )
        )

    elif bbox_w and bbox_h and bbox_w > 0 and bbox_h > 0:
        center_3857 = func.ST_Transform(point, 3857)

        envelope = func.ST_Transform(
            func.ST_MakeEnvelope(
                func.ST_X(center_3857) - bbox_w / 2,  # half width (влево)
                func.ST_Y(center_3857) - bbox_h / 2,  # half height (вниз)
                func.ST_X(center_3857) + bbox_w / 2,  # half width (вправо)
                func.ST_Y(center_3857) + bbox_h / 2,  # half height (вверх)
                3857,
            ),
            4326,
        )

        stmt = stmt.where(func.ST_Intersects(Building.geom, envelope))

    stmt = stmt.limit(limit).offset(offset)
    return (await db.execute(stmt)).scalars().all()


async def list_orgs_by_building(
    db: AsyncSession, building_id: int, limit: int = 100, offset: int = 0
) -> Iterable[Organization]:
    return (
        (
            await db.execute(
                select(Organization)
                .options(
                    joinedload(Organization.building),
                    selectinload(Organization.activities),
                    selectinload(Organization.phones),
                )
                .where(Organization.building_id == building_id)
                .limit(limit)
                .offset(offset)
            )
        )
        .scalars()
        .all()
    )


async def list_orgs_by_activity(
    db: AsyncSession, activity_ids: list[int], limit: int = 100, offset: int = 0
) -> Iterable[Organization]:
    return (
        (
            await db.execute(
                select(Organization)
                .join(OrganizationActivity)
                .join(Activity)
                .options(
                    joinedload(Organization.building),
                    contains_eager(Organization.activities),
                    selectinload(Organization.phones),
                )
                .where(OrganizationActivity.activity_id.in_(activity_ids))
                .limit(limit)
                .offset(offset)
            )
        )
        .unique()
        .scalars()
        .all()
    )


async def search_orgs_by_name(
    db: AsyncSession, name: str, limit: int = 100, offset: int = 0
) -> Iterable[Organization]:
    search = f"%{name.lower()}%"
    return (
        (
            await db.execute(
                select(Organization)
                .options(
                    joinedload(Organization.building),
                    selectinload(Organization.activities),
                    selectinload(Organization.phones),
                )
                .where(func.lower(Organization.name).like(search))
                .limit(limit)
                .offset(offset)
            )
        )
        .scalars()
        .all()
    )


async def get_orgs_by_subtree_activity(
    db: AsyncSession, activity_id: int, limit: int = 100, offset: int = 0
) -> Iterable[Organization]:

    stage_1 = (
        select(Activity.id)
        .where(Activity.id == activity_id)
        .cte("cte", recursive=True)
    )
    stage_2 = select(Activity.id).join(stage_1, stage_1.c.id == Activity.parent_id)
    recursive_q = stage_1.union(stage_2)

    org_ids_subq = select(OrganizationActivity.organization_id).where(
        OrganizationActivity.activity_id.in_(select(recursive_q.c.id))
    )

    return (
        (
            await db.execute(
                select(Organization)
                .options(
                    joinedload(Organization.building),
                    selectinload(Organization.activities),
                    selectinload(Organization.phones),
                )
                .where(Organization.id.in_(org_ids_subq))
                .limit(limit)
                .offset(offset)
            )
        )
        .scalars()
        .all()
    )
