from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(title=settings.app_name, version="0.1.0")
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
