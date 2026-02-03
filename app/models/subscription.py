from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Subscription(Base):
    __tablename__ = "subscriptions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"), nullable=False)
    region_filters: Mapped[list[str]] = mapped_column(ARRAY(String(50)), default=list, nullable=False)
    category_filters: Mapped[list[str]] = mapped_column(ARRAY(String(100)), default=list, nullable=False)
    industry_filters: Mapped[list[str]] = mapped_column(ARRAY(String(100)), default=list, nullable=False)
    severity_threshold: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    company = relationship("Company", back_populates="subscriptions")
