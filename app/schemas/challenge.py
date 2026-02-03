from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ChallengeBase(BaseModel):
    title: str
    description: str | None = None
    category: str
    severity: float = Field(ge=0, le=100)
    confidence: float = Field(ge=0, le=1)
    region_tags: list[str] = Field(default_factory=list)
    industry_tags: list[str] = Field(default_factory=list)
    source_url: str | None = None
    source_name: str | None = None
    detected_at: datetime


class ChallengeCreate(ChallengeBase):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "title": "Sanctions update on dual-use goods",
                    "description": "New restrictions impacting exports to specific regions.",
                    "category": "sanctions",
                    "severity": 85,
                    "confidence": 0.92,
                    "region_tags": ["EU", "UK"],
                    "industry_tags": ["aerospace"],
                    "source_url": "https://example.com/sanctions",
                    "source_name": "OFAC",
                    "detected_at": "2026-02-01T08:30:00Z",
                }
            ]
        }
    )


class ChallengeRead(ChallengeBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class ChallengeSignalCreate(BaseModel):
    challenge_id: int
    signal_type: str
    metadata_json: dict = Field(default_factory=dict)


class ChallengeSignalRead(ChallengeSignalCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
