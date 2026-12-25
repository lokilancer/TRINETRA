"""TRINETRA 2.0 FastAPI entry point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import get_settings
from .routers.agent import router as agent_router

settings = get_settings()
app = FastAPI(
    title="TRINETRA API",
    version="0.1.0",
    description="Cloud coordination API for the TRINETRA dashboard and Windows agent.",
    docs_url="/docs" if settings.app_env != "production" else None,
    redoc_url=None,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)
app.include_router(agent_router)


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "trinetra-api", "version": app.version}
