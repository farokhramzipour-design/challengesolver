import asyncio

from app.db.session import async_session_factory
from app.services.alert_service import AlertService
from app.tasks.celery_app import celery_app


async def _generate() -> int:
    async with async_session_factory() as session:
        service = AlertService(session)
        return await service.generate_alerts_for_all_companies()


@celery_app.task(name="app.tasks.alerts.generate_alerts")
def generate_alerts() -> int:
    return asyncio.run(_generate())
