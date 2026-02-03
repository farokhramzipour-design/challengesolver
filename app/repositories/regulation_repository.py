from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.regulation import Regulation


class RegulationRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, regulation_id: int) -> Regulation | None:
        result = await self.session.execute(select(Regulation).where(Regulation.id == regulation_id))
        return result.scalar_one_or_none()

    async def get_by_code(self, code: str) -> Regulation | None:
        result = await self.session.execute(select(Regulation).where(Regulation.code == code))
        return result.scalar_one_or_none()

    async def list(self, offset: int = 0, limit: int = 50) -> list[Regulation]:
        result = await self.session.execute(select(Regulation).offset(offset).limit(limit))
        return list(result.scalars().all())

    async def create(self, regulation: Regulation) -> Regulation:
        self.session.add(regulation)
        await self.session.commit()
        await self.session.refresh(regulation)
        return regulation
