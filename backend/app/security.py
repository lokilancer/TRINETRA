"""Fail-closed bearer authentication for the initial agent prototype."""
import secrets
from fastapi import Header, HTTPException, status
from .config import get_settings


async def require_agent_token(authorization: str | None = Header(default=None)) -> None:
    settings = get_settings()
    expected = settings.trinetra_agent_token
    if not expected:
        raise HTTPException(status_code=503, detail="Agent authentication is not configured.")
    scheme, _, supplied = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not supplied:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer token required.")
    if not secrets.compare_digest(supplied, expected):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid agent credentials.")
