from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db
from app.schemas.compliance import ComplianceChecklist, ComplianceGenerateRequest
from app.services.compliance_service import ComplianceService

router = APIRouter()


@router.post("/generate", response_model=ComplianceChecklist)
async def generate_compliance(
    request: ComplianceGenerateRequest,
    db: AsyncSession = Depends(get_db),
):
    service = ComplianceService(db)
    try:
        return await service.generate_checklist(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
