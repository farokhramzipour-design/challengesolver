from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import AlertStatus


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"), nullable=False)
    challenge_id: Mapped[int] = mapped_column(ForeignKey("trade_challenges.id"), nullable=False)
    status: Mapped[AlertStatus] = mapped_column(default=AlertStatus.new, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    company = relationship("Company", back_populates="alerts")
    challenge = relationship("TradeChallenge", back_populates="alerts")
