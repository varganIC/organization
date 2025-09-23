from typing import List, Literal

from pydantic import BaseModel, Field

from .geometries import Geometry


class Properties(BaseModel):
    radius: int | None = Field(None, description="Радиус поиска (метры)")
    bbox_width: int | None = Field(
        None, description="Ширина прямоугольной области (метры)"
    )
    bbox_height: int | None = Field(
        None, description="Высота прямоугольной области (метры)"
    )


class Feature(BaseModel):
    type: Literal["Feature"]
    geometry: Geometry
    properties: Properties


class FeatureCollection(BaseModel):
    type: Literal["FeatureCollection"]
    features: List[Feature]
