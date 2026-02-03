from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import Alert
from app.models.company import Company
from app.models.shipment import Shipment
from app.models.trade_challenge import TradeChallenge
from app.schemas.dashboard import DashboardSummary


class DashboardService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def summary(self, company_id: int | None = None) -> DashboardSummary:
        region_stmt = (
            select(
                func.unnest(TradeChallenge.region_tags).label("region"),
                func.avg(TradeChallenge.severity).label("avg_severity"),
                func.count(TradeChallenge.id).label("count"),
            )
            .group_by("region")
            .order_by(func.avg(TradeChallenge.severity).desc())
        )
        region_rows = (await self.session.execute(region_stmt)).all()
        risk_by_region = [
            {"region": row.region, "avg_severity": float(row.avg_severity), "count": row.count}
            for row in region_rows
        ]

        shipment_stmt = select(Shipment.origin_country, Shipment.destination_country)
        if company_id:
            shipment_stmt = shipment_stmt.where(Shipment.company_id == company_id)
        shipments = (await self.session.execute(shipment_stmt)).all()

        route_counts: dict[tuple[str, str], int] = {}
        for origin, destination in shipments:
            route_counts[(origin, destination)] = route_counts.get((origin, destination), 0) + 1

        alert_stmt = select(Alert.company_id, func.count(Alert.id)).group_by(Alert.company_id)
        if company_id:
            alert_stmt = alert_stmt.where(Alert.company_id == company_id)
        alert_counts = {row.company_id: row[1] for row in (await self.session.execute(alert_stmt)).all()}

        risk_by_route = [
            {
                "route": f"{origin}->{destination}",
                "shipment_count": count,
                "alert_count": alert_counts.get(company_id, 0) if company_id else sum(alert_counts.values()),
            }
            for (origin, destination), count in route_counts.items()
        ]

        unique_origins = {origin for origin, _ in shipments}
        risk_by_port = [
            {
                "port": origin,
                "shipment_count": sum(1 for o, _ in shipments if o == origin),
            }
            for origin in unique_origins
        ]

        risk_by_company = []
        if company_id is None:
            company_rows = (await self.session.execute(select(Company.id, Company.name))).all()
            for cid, name in company_rows:
                risk_by_company.append(
                    {"company_id": cid, "company_name": name, "alert_count": alert_counts.get(cid, 0)}
                )

        return DashboardSummary(
            risk_by_region=risk_by_region,
            risk_by_route=risk_by_route,
            risk_by_port=risk_by_port,
            risk_by_company=risk_by_company,
        )
