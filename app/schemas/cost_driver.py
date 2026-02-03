from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import CostDriverType


class CostDriverSnapshotCreate(BaseModel):
    driver_type: CostDriverType
    base_currency: str
    quote_currency: str | None = None
    value: float
    captured_at: datetime


class CostDriverSnapshotRead(CostDriverSnapshotCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class CostImpactRequest(BaseModel):
    shipment_id: int
    fx_shock_pct: float = 0.0
    energy_shock_pct: float = 0.0
    insurance_shock_pct: float = 0.0

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "shipment_id": 1,
                    "fx_shock_pct": 5,
                    "energy_shock_pct": 10,
                    "insurance_shock_pct": 3,
                }
            ]
        }
    }


class CostImpactResponse(BaseModel):
    shipment_id: int
    baseline_cost: float
    shocked_cost: float
    delta_cost: float
    breakdown: dict
