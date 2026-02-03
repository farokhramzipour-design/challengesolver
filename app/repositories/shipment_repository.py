from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.shipment import Shipment


class ShipmentRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, shipment_id: int) -> Shipment | None:
        result = await self.session.execute(select(Shipment).where(Shipment.id == shipment_id))
        return result.scalar_one_or_none()

    async def list_for_company(self, company_id: int, offset: int = 0, limit: int = 50) -> list[Shipment]:
        result = await self.session.execute(
            select(Shipment).where(Shipment.company_id == company_id).offset(offset).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, shipment: Shipment) -> Shipment:
        self.session.add(shipment)
        await self.session.commit()
        await self.session.refresh(shipment)
        return shipment

    async def update(self, shipment: Shipment) -> Shipment:
        self.session.add(shipment)
        await self.session.commit()
        await self.session.refresh(shipment)
        return shipment

    async def delete(self, shipment: Shipment) -> None:
        await self.session.delete(shipment)
        await self.session.commit()
