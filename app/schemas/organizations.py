from typing import List

from pydantic import BaseModel, Field

from app.schemas.activities import Activity
from app.schemas.buildings import Building
from app.schemas.geojson.features import FeatureCollection


class Phone(BaseModel):
    phone: str

    class Config:
        from_attributes = True


class OrganizationBase(BaseModel):
    name: str
    building_id: int
    activity_ids: List[int]
    phones: List[str]


class OrganizationCreate(OrganizationBase):
    pass


class Organization(BaseModel):
    id: int
    name: str
    building: Building
    phones: List[Phone]
    activities: List[Activity]

    class Config:
        from_attributes = True


class OrganizationSearch(BaseModel):
    building_id: int = Field(
        default=None, description="Индетификатор здания", examples=[1]
    )
    name: str = Field(
        default=None,
        description="Наименование организации",
        examples=["Чистое Молоко"],
    )
    activity_id: int = Field(
        default=None, description="Индетификатор вида деятельности", examples=[1]
    )
    include_subtree: bool = Field(default=False)
    geo: FeatureCollection = Field(default=None, description="Фильтр гео поиска")
    limit: int = Field(default=100, ge=1, le=500)
    offset: int = Field(default=0, ge=0)
