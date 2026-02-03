from datetime import date

from pydantic import BaseModel, Field

from app.models.enums import RiskLevel


class ComplianceGenerateRequest(BaseModel):
    shipment_id: int | None = None
    product_category: str | None = None
    origin_country: str | None = None
    destination_country: str | None = None
    regulation_code: str | None = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "shipment_id": 1,
                    "regulation_code": "CBAM",
                }
            ]
        }
    }


class ComplianceTask(BaseModel):
    title: str
    description: str | None = None
    required_docs: list[str] = Field(default_factory=list)
    due_date: date
    risk_level: RiskLevel


class ComplianceChecklist(BaseModel):
    regulation_code: str
    regulation_title: str
    template_name: str
    template_version: str
    tasks: list[ComplianceTask]
