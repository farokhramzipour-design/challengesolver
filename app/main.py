from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routers import api_router
from app.core.config import settings


def create_app() -> FastAPI:
    app = FastAPI(
        title="Trade Intelligence & Compliance Platform",
        version="0.1.0",
        description="MVP backend for trade challenges, compliance, and cost impact analysis.",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router)
    return app


app = create_app()
