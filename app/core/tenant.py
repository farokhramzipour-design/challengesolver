from fastapi import HTTPException

from app.models.user import User


def ensure_company_access(user: User, company_id: int) -> None:
    if user.role.value == "admin":
        return
    if user.company_id != company_id:
        raise HTTPException(status_code=403, detail="Not allowed")
