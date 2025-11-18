from pydantic import BaseModel
from datetime import datetime


class StationBase(BaseModel):
    id: int
    provider_id: str | None
    external_id: str | None
    name: str | None
    lat: float | None
    lon: float | None
    capacity: int | None
    last_imported_at: datetime | None

    class Config:
        orm_mode = True
