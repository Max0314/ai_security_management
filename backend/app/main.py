from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.config import get_settings
from app.db import Base, SessionLocal, engine
from app.services.policy import seed_system_rules


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings = get_settings()
    if settings.environment in {"local", "test"}:
        Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        seed_system_rules(session)
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        root_path=settings.root_path,
        lifespan=lifespan,
        docs_url="/api/docs",
        openapi_url="/api/openapi.json",
        redoc_url=None,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(router, prefix=settings.api_prefix)

    @application.get("/mcp/health")
    def mcp_health() -> dict[str, str]:
        return {"status": "ok", "surface": "mcp"}

    @application.get("/oauth/dingtalk/callback")
    def dingtalk_callback_placeholder() -> dict[str, str]:
        return {"status": "pending", "provider": "dingtalk"}

    return application


app = create_app()
