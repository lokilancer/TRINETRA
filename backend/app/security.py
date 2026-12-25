"""Supabase user-session and per-device bearer authentication."""
import hashlib
import httpx
from fastapi import Header, HTTPException, status
from .config import get_settings
from .database import select_rows, update_rows

async def require_user(authorization: str | None = Header(default=None)) -> dict:
    settings = get_settings()
    if not settings.supabase_url or not settings.supabase_publishable_key:
        raise HTTPException(status_code=503, detail="Supabase Auth is not configured.")
    scheme, _, token = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=401, detail="A signed-in session is required.")
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(f"{settings.supabase_url.rstrip('/')}/auth/v1/user",
            headers={"apikey": settings.supabase_publishable_key, "Authorization": f"Bearer {token}"})
    if response.status_code != 200:
        raise HTTPException(status_code=401, detail="Your session is invalid or expired.")
    user = response.json()
    if not user.get("id"):
        raise HTTPException(status_code=401, detail="The session has no user identity.")
    return {"id": user["id"], "email": user.get("email")}

async def require_agent(authorization: str | None = Header(default=None)) -> dict:
    scheme, _, token = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Device credentials required.")
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    rows = await select_rows("devices", {
        "select": "id,user_id,device_key,display_name,agent_version",
        "agent_token_hash": f"eq.{token_hash}", "status": "neq.revoked", "revoked_at": "is.null", "limit": "1"})
    if not rows:
        raise HTTPException(status_code=401, detail="Device credentials are invalid or revoked.")
    device = rows[0]
    await update_rows("devices", {"id": f"eq.{device['id']}"}, {"last_seen_at": "now()", "status": "online"})
    return device

def hash_pairing_code(code: str) -> str:
    return hashlib.sha256(code.strip().upper().encode("utf-8")).hexdigest()
