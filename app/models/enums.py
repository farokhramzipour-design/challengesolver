import enum


class UserRole(str, enum.Enum):
    admin = "admin"
    analyst = "analyst"
    company_user = "company_user"


class AlertStatus(str, enum.Enum):
    new = "new"
    seen = "seen"
    acted = "acted"


class CostDriverType(str, enum.Enum):
    fx = "fx"
    energy = "energy"
    insurance = "insurance"
    tariff = "tariff"


class RiskLevel(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"
