from sqlalchemy import asc, desc, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.trade_challenge import TradeChallenge


class ChallengeRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, challenge: TradeChallenge) -> TradeChallenge:
        self.session.add(challenge)
        await self.session.commit()
        await self.session.refresh(challenge)
        return challenge

    async def get_by_id(self, challenge_id: int) -> TradeChallenge | None:
        result = await self.session.execute(select(TradeChallenge).where(TradeChallenge.id == challenge_id))
        return result.scalar_one_or_none()

    async def list(
        self,
        region: str | None = None,
        category: str | None = None,
        industry: str | None = None,
        min_severity: float | None = None,
        q: str | None = None,
        sort_by: str = "created_at",
        sort_dir: str = "desc",
        offset: int = 0,
        limit: int = 50,
    ) -> list[TradeChallenge]:
        stmt = select(TradeChallenge)

        if region:
            stmt = stmt.where(TradeChallenge.region_tags.overlap([region]))
        if category:
            stmt = stmt.where(TradeChallenge.category == category)
        if industry:
            stmt = stmt.where(TradeChallenge.industry_tags.overlap([industry]))
        if min_severity is not None:
            stmt = stmt.where(TradeChallenge.severity >= min_severity)
        if q:
            stmt = stmt.where(
                or_(
                    TradeChallenge.title.ilike(f"%{q}%"),
                    TradeChallenge.description.ilike(f"%{q}%"),
                )
            )

        sort_column = {
            "created_at": TradeChallenge.created_at,
            "severity": TradeChallenge.severity,
            "detected_at": TradeChallenge.detected_at,
        }.get(sort_by, TradeChallenge.created_at)
        stmt = stmt.order_by(desc(sort_column) if sort_dir == "desc" else asc(sort_column))

        result = await self.session.execute(stmt.offset(offset).limit(limit))
        return list(result.scalars().all())
