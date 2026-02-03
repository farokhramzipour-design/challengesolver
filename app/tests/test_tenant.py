import pytest

from app.core.tenant import ensure_company_access
from app.models.enums import UserRole
from app.models.user import User


def test_tenant_access_allows_admin():
    user = User(email="a@b.com", hashed_password="x", role=UserRole.admin, company_id=None)
    ensure_company_access(user, company_id=123)


def test_tenant_access_allows_same_company():
    user = User(email="u@b.com", hashed_password="x", role=UserRole.company_user, company_id=5)
    ensure_company_access(user, company_id=5)


def test_tenant_access_denies_other_company():
    user = User(email="u@b.com", hashed_password="x", role=UserRole.company_user, company_id=5)
    with pytest.raises(Exception):
        ensure_company_access(user, company_id=6)
