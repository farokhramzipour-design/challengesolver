from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db, require_roles
from app.models.regulation import Regulation
from app.models.user import User
from app.repositories.regulation_repository import RegulationRepository
from app.schemas.regulation import RegulationCreate, RegulationRead

router = APIRouter()


@router.post("/", response_model=RegulationRead, status_code=status.HTTP_201_CREATED)
async def create_regulation(
    data: RegulationCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(["admin", "analyst"])),
):
    repo = RegulationRepository(db)
    regulation = Regulation(**data.model_dump())
    return await repo.create(regulation)


@router.get("/", response_model=list[RegulationRead])
async def list_regulations(
    offset: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
):
    repo = RegulationRepository(db)
    return await repo.list(offset=offset, limit=limit)


@router.get("/{regulation_id}", response_model=RegulationRead)
async def get_regulation(regulation_id: int, db: AsyncSession = Depends(get_db)):
    repo = RegulationRepository(db)
    regulation = await repo.get_by_id(regulation_id)
    if regulation is None:
        raise HTTPException(status_code=404, detail="Regulation not found")
    return regulation
