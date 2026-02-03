from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_db, require_roles
from app.models.shipment import Shipment
from app.models.user import User
from app.repositories.shipment_repository import ShipmentRepository
from app.core.tenant import ensure_company_access
from app.schemas.shipment import ShipmentCreate, ShipmentRead, ShipmentUpdate

router = APIRouter()


@router.get("/", response_model=list[ShipmentRead])
async def list_shipments(
    offset: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if current_user.company_id is None:
        raise HTTPException(status_code=403, detail="Company context required")
    repo = ShipmentRepository(db)
    return await repo.list_for_company(current_user.company_id, offset=offset, limit=limit)


@router.post("/", response_model=ShipmentRead, status_code=status.HTTP_201_CREATED)
async def create_shipment(
    data: ShipmentCreate,
    current_user: User = Depends(require_roles(["company_user", "admin"])),
    db: AsyncSession = Depends(get_db),
):
    if current_user.company_id is None:
        raise HTTPException(status_code=403, detail="Company context required")
    repo = ShipmentRepository(db)
    shipment = Shipment(company_id=current_user.company_id, **data.model_dump())
    return await repo.create(shipment)


@router.get("/{shipment_id}", response_model=ShipmentRead)
async def get_shipment(
    shipment_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = ShipmentRepository(db)
    shipment = await repo.get_by_id(shipment_id)
    if shipment is None:
        raise HTTPException(status_code=404, detail="Shipment not found")
    ensure_company_access(current_user, shipment.company_id)
    return shipment


@router.put("/{shipment_id}", response_model=ShipmentRead)
async def update_shipment(
    shipment_id: int,
    data: ShipmentUpdate,
    current_user: User = Depends(require_roles(["company_user", "admin"])),
    db: AsyncSession = Depends(get_db),
):
    repo = ShipmentRepository(db)
    shipment = await repo.get_by_id(shipment_id)
    if shipment is None:
        raise HTTPException(status_code=404, detail="Shipment not found")
    ensure_company_access(current_user, shipment.company_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(shipment, field, value)
    return await repo.update(shipment)


@router.delete("/{shipment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_shipment(
    shipment_id: int,
    current_user: User = Depends(require_roles(["company_user", "admin"])),
    db: AsyncSession = Depends(get_db),
):
    repo = ShipmentRepository(db)
    shipment = await repo.get_by_id(shipment_id)
    if shipment is None:
        raise HTTPException(status_code=404, detail="Shipment not found")
    ensure_company_access(current_user, shipment.company_id)
    await repo.delete(shipment)
    return None
