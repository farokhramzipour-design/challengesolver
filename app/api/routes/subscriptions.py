from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_db, require_roles
from app.models.subscription import Subscription
from app.models.user import User
from app.repositories.subscription_repository import SubscriptionRepository
from app.core.tenant import ensure_company_access
from app.schemas.subscription import SubscriptionCreate, SubscriptionRead

router = APIRouter()


@router.get("/", response_model=list[SubscriptionRead])
async def list_subscriptions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if current_user.company_id is None:
        raise HTTPException(status_code=403, detail="Company context required")
    repo = SubscriptionRepository(db)
    return await repo.list_for_company(current_user.company_id)


@router.post("/", response_model=SubscriptionRead, status_code=status.HTTP_201_CREATED)
async def create_subscription(
    data: SubscriptionCreate,
    current_user: User = Depends(require_roles(["company_user", "admin"])),
    db: AsyncSession = Depends(get_db),
):
    if current_user.company_id is None:
        raise HTTPException(status_code=403, detail="Company context required")
    repo = SubscriptionRepository(db)
    subscription = Subscription(company_id=current_user.company_id, **data.model_dump())
    return await repo.create(subscription)


@router.put("/{subscription_id}", response_model=SubscriptionRead)
async def update_subscription(
    subscription_id: int,
    data: SubscriptionCreate,
    current_user: User = Depends(require_roles(["company_user", "admin"])),
    db: AsyncSession = Depends(get_db),
):
    repo = SubscriptionRepository(db)
    subscription = await repo.get_by_id(subscription_id)
    if subscription is None:
        raise HTTPException(status_code=404, detail="Subscription not found")
    ensure_company_access(current_user, subscription.company_id)
    for field, value in data.model_dump().items():
        setattr(subscription, field, value)
    return await repo.update(subscription)


@router.delete("/{subscription_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_subscription(
    subscription_id: int,
    current_user: User = Depends(require_roles(["company_user", "admin"])),
    db: AsyncSession = Depends(get_db),
):
    repo = SubscriptionRepository(db)
    subscription = await repo.get_by_id(subscription_id)
    if subscription is None:
        raise HTTPException(status_code=404, detail="Subscription not found")
    ensure_company_access(current_user, subscription.company_id)
    await repo.delete(subscription)
    return None
