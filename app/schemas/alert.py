from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import AlertStatus


class AlertRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_id: int
    challenge_id: int
    status: AlertStatus
    created_at: datetime


class AlertUpdate(BaseModel):
    status: AlertStatus
