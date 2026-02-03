from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.enums import CostDriverType


class CostDriverSnapshot(Base):
    __tablename__ = "cost_driver_snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    driver_type: Mapped[CostDriverType] = mapped_column(nullable=False)
    base_currency: Mapped[str] = mapped_column(String(10), nullable=False)
    quote_currency: Mapped[str | None] = mapped_column(String(10))
    value: Mapped[float] = mapped_column(Float, nullable=False)
    captured_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
