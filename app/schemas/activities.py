from pydantic import BaseModel


class ActivityBase(BaseModel):
    name: str
    parent_id: int | None = None


class ActivityCreate(ActivityBase):
    pass


class Activity(BaseModel):
    id: int
    name: str
    parent_id: int | None
    level: int

    class Config:
        from_attributes = True
