from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class RegulationBase(BaseModel):
    code: str
    title: str
    summary: str | None = None
    region: str
    effective_from: date | None = None
    source_url: str | None = None


class RegulationCreate(RegulationBase):
    pass


class RegulationRead(RegulationBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
