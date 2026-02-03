from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SubscriptionBase(BaseModel):
    region_filters: list[str] = Field(default_factory=list)
    category_filters: list[str] = Field(default_factory=list)
    industry_filters: list[str] = Field(default_factory=list)
    severity_threshold: float = Field(default=0.0, ge=0, le=100)


class SubscriptionCreate(SubscriptionBase):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "region_filters": ["EU"],
                    "category_filters": ["port_congestion", "sanctions"],
                    "industry_filters": ["automotive"],
                    "severity_threshold": 70,
                }
            ]
        }
    )


class SubscriptionRead(SubscriptionBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_id: int
    created_at: datetime
