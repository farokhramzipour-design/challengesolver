from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db
from app.schemas.cost_driver import CostImpactRequest, CostImpactResponse
from app.services.cost_impact_service import CostImpactService

router = APIRouter()


@router.post("/simulate", response_model=CostImpactResponse)
async def simulate_cost_impact(
    request: CostImpactRequest,
    db: AsyncSession = Depends(get_db),
):
    service = CostImpactService(db)
    try:
        return await service.simulate(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
