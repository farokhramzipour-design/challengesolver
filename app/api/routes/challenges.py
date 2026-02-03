from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db, require_roles
from app.models.trade_challenge import TradeChallenge
from app.models.user import User
from app.repositories.challenge_repository import ChallengeRepository
from app.schemas.challenge import ChallengeCreate, ChallengeRead

router = APIRouter()


@router.post("/", response_model=ChallengeRead, status_code=status.HTTP_201_CREATED)
async def create_challenge(
    data: ChallengeCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(["admin", "analyst"])),
):
    repo = ChallengeRepository(db)
    challenge = TradeChallenge(**data.model_dump())
    return await repo.create(challenge)


@router.get("/", response_model=list[ChallengeRead])
async def list_challenges(
    region: str | None = None,
    category: str | None = None,
    industry: str | None = None,
    min_severity: float | None = None,
    q: str | None = None,
    sort_by: str = "created_at",
    sort_dir: str = "desc",
    offset: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
):
    repo = ChallengeRepository(db)
    return await repo.list(
        region=region,
        category=category,
        industry=industry,
        min_severity=min_severity,
        q=q,
        sort_by=sort_by,
        sort_dir=sort_dir,
        offset=offset,
        limit=limit,
    )


@router.get("/{challenge_id}", response_model=ChallengeRead)
async def get_challenge(challenge_id: int, db: AsyncSession = Depends(get_db)):
    repo = ChallengeRepository(db)
    challenge = await repo.get_by_id(challenge_id)
    if challenge is None:
        raise HTTPException(status_code=404, detail="Challenge not found")
    return challenge
