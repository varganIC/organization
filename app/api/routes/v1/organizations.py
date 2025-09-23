from fastapi import APIRouter, Body, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.crud import crud_organization as crud
from app.db.database import get_db
from app.schemas.organizations import Organization, OrganizationSearch


router = APIRouter(prefix="/organizations", tags=["Организация"])


@router.get(
    "/{org_id}",
    summary="Вывод информации об организации по её идентификатору",
    response_model=Organization,
)
async def get_organization(org_id: int, db: AsyncSession = Depends(get_db)):
    org = await crud.get_organization(db, org_id)
    if org is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found"
        )
    return Organization.model_validate(obj=org)


@router.post(
    "/filter",
    summary="Поиск орагнизаций по фильтрам",
    response_model=list[Organization],
)
async def list_orgs(
    body: OrganizationSearch = Body(...),
    db: AsyncSession = Depends(get_db),
):
    orgs = []

    if body.building_id:
        orgs = await crud.list_orgs_by_building(
            db, body.building_id, body.limit, body.offset
        )

    elif body.activity_id:
        if body.include_subtree:
            orgs = await crud.get_orgs_by_subtree_activity(db, body.activity_id)
        else:
            orgs = await crud.list_orgs_by_activity(
                db, [body.activity_id], body.limit, body.offset
            )

    elif body.name:
        orgs = await crud.search_orgs_by_name(db, body.name, body.limit, body.offset)

    elif body.geo:
        for feature in body.geo.features:
            items = await crud.list_orgs_by_geojson(
                db, feature, body.limit, body.offset
            )
            orgs.extend(items)

    else:
        orgs = await crud.get_organizations_all(db, body.limit, body.offset)

    return [Organization.model_validate(o) for o in orgs]
