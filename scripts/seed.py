import asyncio
from datetime import datetime, timedelta

from app.core.security import hash_password
from app.db.session import async_session_factory
from app.models.alert import Alert
from app.models.company import Company
from app.models.compliance_task_template import ComplianceTaskTemplate
from app.models.compliance_template import ComplianceTemplate
from app.models.cost_driver_snapshot import CostDriverSnapshot
from app.models.enums import CostDriverType, RiskLevel, UserRole
from app.models.regulation import Regulation
from app.models.shipment import Shipment
from app.models.subscription import Subscription
from app.models.trade_challenge import TradeChallenge
from app.models.user import User


async def seed() -> None:
    async with async_session_factory() as session:
        company = Company(name="Acme Trade", industry="Manufacturing", country="UK")
        admin = User(
            email="admin@acme.com",
            hashed_password=hash_password("admin123"),
            role=UserRole.admin,
        )
        analyst = User(
            email="analyst@acme.com",
            hashed_password=hash_password("analyst123"),
            role=UserRole.analyst,
        )
        company_user = User(
            email="user@acme.com",
            hashed_password=hash_password("user123"),
            role=UserRole.company_user,
            company=company,
        )

        challenge = TradeChallenge(
            title="Port congestion in Rotterdam",
            description="Delays due to labor shortage.",
            category="port_congestion",
            severity=78,
            confidence=0.84,
            region_tags=["EU"],
            industry_tags=["automotive"],
            source_url="https://example.com/port",
            source_name="Port Authority",
            detected_at=datetime.utcnow() - timedelta(days=1),
        )

        subscription = Subscription(
            company=company,
            region_filters=["EU"],
            category_filters=["port_congestion"],
            industry_filters=["automotive"],
            severity_threshold=70,
        )

        regulation = Regulation(
            code="CBAM",
            title="Carbon Border Adjustment Mechanism",
            summary="CBAM reporting for imports into EU.",
            region="EU",
            effective_from=datetime.utcnow().date(),
            source_url="https://example.com/cbam",
        )
        template = ComplianceTemplate(regulation=regulation, name="CBAM Basic", version="v1")
        task = ComplianceTaskTemplate(
            template=template,
            title="Collect emissions data",
            description="Gather supplier emissions data.",
            required_docs=["Supplier emissions report"],
            default_due_days=14,
            risk_level=RiskLevel.high,
        )

        shipment = Shipment(
            company=company,
            origin_country="UK",
            destination_country="DE",
            incoterm="DAP",
            product_category="steel",
            declared_value=250000,
            currency="GBP",
        )

        fx = CostDriverSnapshot(
            driver_type=CostDriverType.fx,
            base_currency="GBP",
            quote_currency="EUR",
            value=1.15,
            captured_at=datetime.utcnow(),
        )
        energy = CostDriverSnapshot(
            driver_type=CostDriverType.energy,
            base_currency="EUR",
            value=0.05,
            captured_at=datetime.utcnow(),
        )
        insurance = CostDriverSnapshot(
            driver_type=CostDriverType.insurance,
            base_currency="EUR",
            value=0.02,
            captured_at=datetime.utcnow(),
        )
        tariff = CostDriverSnapshot(
            driver_type=CostDriverType.tariff,
            base_currency="EUR",
            value=0.03,
            captured_at=datetime.utcnow(),
        )

        session.add_all(
            [
                company,
                admin,
                analyst,
                company_user,
                challenge,
                subscription,
                regulation,
                template,
                task,
                shipment,
                fx,
                energy,
                insurance,
                tariff,
            ]
        )
        await session.commit()

        alert = Alert(company_id=company.id, challenge_id=challenge.id)
        session.add(alert)
        await session.commit()


if __name__ == "__main__":
    asyncio.run(seed())
