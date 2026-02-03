from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.cost_driver_snapshot import CostDriverSnapshot
from app.models.enums import CostDriverType


class CostDriverRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, snapshot: CostDriverSnapshot) -> CostDriverSnapshot:
        self.session.add(snapshot)
        await self.session.commit()
        await self.session.refresh(snapshot)
        return snapshot

    async def latest_by_type(self, driver_type: CostDriverType) -> CostDriverSnapshot | None:
        result = await self.session.execute(
            select(CostDriverSnapshot)
            .where(CostDriverSnapshot.driver_type == driver_type)
            .order_by(desc(CostDriverSnapshot.captured_at))
        )
        return result.scalars().first()
