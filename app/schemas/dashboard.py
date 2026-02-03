from pydantic import BaseModel


class DashboardSummary(BaseModel):
    risk_by_region: list[dict]
    risk_by_route: list[dict]
    risk_by_port: list[dict]
    risk_by_company: list[dict]
