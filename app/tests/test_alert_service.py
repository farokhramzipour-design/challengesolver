from datetime import datetime

import pytest

from app.models.subscription import Subscription
from app.models.trade_challenge import TradeChallenge
from app.services.alert_service import AlertService


class FakeScalars:
    def __init__(self, items):
        self._items = items

    def all(self):
        return self._items


class FakeResult:
    def __init__(self, items):
        self._items = items

    def scalars(self):
        return FakeScalars(self._items)


class FakeSession:
    def __init__(self, results):
        self._results = results
        self.added = []
        self.committed = False

    async def execute(self, *_args, **_kwargs):
        return self._results.pop(0)

    def add(self, item):
        self.added.append(item)

    async def commit(self):
        self.committed = True


@pytest.mark.asyncio
async def test_generate_alerts_for_company_creates_alerts():
    subscription = Subscription(company_id=1, region_filters=[], category_filters=[], industry_filters=[])
    challenge = TradeChallenge(
        title="Test",
        description=None,
        category="sanctions",
        severity=90,
        confidence=0.9,
        region_tags=["EU"],
        industry_tags=["finance"],
        source_url=None,
        source_name=None,
        detected_at=datetime.utcnow(),
    )
    challenge.id = 10

    session = FakeSession([FakeResult([subscription]), FakeResult([challenge])])
    service = AlertService(session)

    created = await service.generate_alerts_for_company(company_id=1)

    assert created == 1
    assert session.committed is True
    assert len(session.added) == 1
