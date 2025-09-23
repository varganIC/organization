import asyncio

from sqlalchemy import Row, and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import async_session
from app.models.activities import Activity
from app.models.buildings import Building
from app.models.organizations import (
    Organization,
    OrganizationActivity,
    OrganizationPhone,
)


async def ensure_building(
    db: AsyncSession, address: str, lat: float, lon: float
) -> Row[Building]:
    b = (
        (await db.execute(select(Building).where(Building.address == address)))
        .scalars()
        .first()
    )
    if b:
        return b
    b = Building(address=address, latitude=lat, longitude=lon)
    db.add(b)
    await db.commit()
    return b


async def ensure_activity_chain(db: AsyncSession, chain: list[str]) -> Activity:
    parent: Activity | None = None
    for level, name in enumerate(chain, start=1):
        if parent is None:
            condition = Activity.parent_id.is_(None)
        else:
            condition = Activity.parent_id == parent.id

        q = (
            (
                await db.execute(
                    select(Activity).where(and_(Activity.name == name, condition))
                )
            )
            .scalars()
            .first()
        )

        if q:
            parent = q
            continue
        a = Activity(name=name, parent_id=parent.id if parent else None, level=level)
        db.add(a)
        await db.commit()
        await db.refresh(a)
        parent = a

    return parent


async def add_org(
    db: AsyncSession,
    name: str,
    b: Building,
    phones: list[str],
    activities: list[Activity],
):
    org = Organization(name=name, building_id=b.id)
    db.add(org)
    await db.commit()
    await db.refresh(org)
    for p in phones:
        db.add(OrganizationPhone(organization_id=org.id, phone=p))
    for a in activities:
        db.add(OrganizationActivity(organization_id=org.id, activity_id=a.id))
    await db.commit()


async def main():
    async with async_session() as db:
        # Buildings
        b1 = await ensure_building(
            db, "г. Москва, ул. Ленина 1, офис 3", 55.7558, 37.6176
        )
        b2 = await ensure_building(db, "Новосибирск, Блюхера 32/1", 55.049, 82.932)
        b3 = await ensure_building(db, "СПб, Невский 10", 59.935, 30.325)

        # Activities tree
        meat = await ensure_activity_chain(db, ["Еда", "Мясная продукция"])  # level 2
        dairy = await ensure_activity_chain(
            db, ["Еда", "Молочная продукция"]
        )  # level 2

        cars = await ensure_activity_chain(db, ["Автомобили"])  # level 1
        trucks = await ensure_activity_chain(
            db, ["Автомобили", "Грузовые"]
        )  # level 2
        cars_light = await ensure_activity_chain(
            db, ["Автомобили", "Легковые"]
        )  # level 2
        parts = await ensure_activity_chain(
            db, ["Автомобили", "Легковые", "Запчасти"]
        )  # level 3
        accessories = await ensure_activity_chain(
            db, ["Автомобили", "Легковые", "Аксессуары"]
        )  # level 3

        # Orgs
        await add_org(
            db,
            "ООО Рога и Копыта",
            b2,
            ["2-222-222", "3-333-333", "+7-923-666-13-13"],
            [meat, dairy],
        )
        await add_org(db, "Чистое Молоко", b1, ["+7-495-000-00-01"], [dairy])
        await add_org(db, "Автозапчасти 24", b3, ["+7-812-700-10-10"], [parts])


if __name__ == "__main__":
    asyncio.run(main())
