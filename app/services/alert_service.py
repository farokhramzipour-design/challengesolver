from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import Alert
from app.models.subscription import Subscription
from app.models.trade_challenge import TradeChallenge


class AlertService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def generate_alerts_for_company(self, company_id: int) -> int:
        subscriptions = await self.session.execute(
            select(Subscription).where(Subscription.company_id == company_id)
        )
        subscriptions_list = list(subscriptions.scalars().all())
        if not subscriptions_list:
            return 0

        created = 0
        seen_challenges: set[int] = set()

        for subscription in subscriptions_list:
            stmt = (
                select(TradeChallenge)
                .outerjoin(
                    Alert,
                    and_(
                        Alert.challenge_id == TradeChallenge.id,
                        Alert.company_id == company_id,
                    ),
                )
                .where(Alert.id.is_(None))
            )

            if subscription.region_filters:
                stmt = stmt.where(TradeChallenge.region_tags.overlap(subscription.region_filters))
            if subscription.category_filters:
                stmt = stmt.where(TradeChallenge.category.in_(subscription.category_filters))
            if subscription.industry_filters:
                stmt = stmt.where(TradeChallenge.industry_tags.overlap(subscription.industry_filters))
            stmt = stmt.where(TradeChallenge.severity >= subscription.severity_threshold)

            results = await self.session.execute(stmt)
            challenges = list(results.scalars().all())

            for challenge in challenges:
                if challenge.id in seen_challenges:
                    continue
                seen_challenges.add(challenge.id)
                self.session.add(Alert(company_id=company_id, challenge_id=challenge.id))
                created += 1

        if created:
            await self.session.commit()
        return created

    async def generate_alerts_for_all_companies(self) -> int:
        result = await self.session.execute(select(Subscription.company_id).distinct())
        company_ids = [row[0] for row in result.all()]
        total = 0
        for company_id in company_ids:
            total += await self.generate_alerts_for_company(company_id)
        return total
