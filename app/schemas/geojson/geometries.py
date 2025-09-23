from typing import List, Literal, Union

from pydantic import BaseModel, Field


# Базовые типы координат

NumType = Union[float, int]

Position = Union[List[NumType], List[NumType]]


# Геометрии
class Point(BaseModel):
    type: Literal["Point"] = Field(description="Тип геометрии")
    coordinates: Position = Field(description="Координаты")


Geometry = Union[Point]
