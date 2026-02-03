from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import RiskLevel


class ComplianceTaskTemplate(Base):
    __tablename__ = "compliance_task_templates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    template_id: Mapped[int] = mapped_column(ForeignKey("compliance_templates.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    required_docs: Mapped[list[str]] = mapped_column(ARRAY(String(100)), default=list, nullable=False)
    default_due_days: Mapped[int] = mapped_column(Integer, default=7, nullable=False)
    risk_level: Mapped[RiskLevel] = mapped_column(default=RiskLevel.medium, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    template = relationship("ComplianceTemplate", back_populates="tasks")
