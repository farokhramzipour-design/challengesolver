from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.repositories.alert_repository import AlertRepository
from app.core.tenant import ensure_company_access
from app.schemas.alert import AlertRead, AlertUpdate

router = APIRouter()


@router.get("/", response_model=list[AlertRead])
async def list_alerts(
    offset: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if current_user.company_id is None:
        raise HTTPException(status_code=403, detail="Company context required")
    repo = AlertRepository(db)
    return await repo.list_for_company(current_user.company_id, offset=offset, limit=limit)


@router.patch("/{alert_id}", response_model=AlertRead)
async def update_alert(
    alert_id: int,
    data: AlertUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = AlertRepository(db)
    alert = await repo.get_by_id(alert_id)
    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    ensure_company_access(current_user, alert.company_id)
    alert.status = data.status
    return await repo.update(alert)
