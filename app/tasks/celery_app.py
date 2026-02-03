from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "trade_intel",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.timezone = "UTC"
celery_app.conf.beat_schedule = {
    "generate-alerts-every-5-min": {
        "task": "app.tasks.alerts.generate_alerts",
        "schedule": 300.0,
    }
}
