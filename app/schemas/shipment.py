from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ShipmentBase(BaseModel):
    origin_country: str
    destination_country: str
    incoterm: str
    product_category: str
    declared_value: float = Field(gt=0)
    currency: str


class ShipmentCreate(ShipmentBase):
    pass


class ShipmentUpdate(BaseModel):
    origin_country: str | None = None
    destination_country: str | None = None
    incoterm: str | None = None
    product_category: str | None = None
    declared_value: float | None = Field(default=None, gt=0)
    currency: str | None = None


class ShipmentRead(ShipmentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_id: int
    created_at: datetime
