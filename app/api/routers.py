from fastapi import APIRouter

from app.api.routes import alerts, auth, challenges, companies, compliance, cost_impact, dashboard, regulations, shipments, subscriptions

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(companies.router, prefix="/companies", tags=["companies"])
api_router.include_router(challenges.router, prefix="/challenges", tags=["challenges"])
api_router.include_router(subscriptions.router, prefix="/subscriptions", tags=["subscriptions"])
api_router.include_router(alerts.router, prefix="/alerts", tags=["alerts"])
api_router.include_router(regulations.router, prefix="/regulations", tags=["regulations"])
api_router.include_router(compliance.router, prefix="/compliance", tags=["compliance"])
api_router.include_router(shipments.router, prefix="/shipments", tags=["shipments"])
api_router.include_router(cost_impact.router, prefix="/cost-impact", tags=["cost-impact"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
