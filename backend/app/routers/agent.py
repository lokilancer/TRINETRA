"""Authenticated pairing and outbound Windows-agent endpoints."""
from datetime import datetime, timedelta, timezone
import hashlib
import secrets
import httpx
from fastapi import APIRouter, Depends, HTTPException, Response, status
from ..config import get_settings
from ..database import rpc, select_rows, update_rows
from ..schemas import AgentHeartbeat, PairingExchangeRequest, PairingSessionRequest
from ..security import hash_pairing_code, require_agent, require_user

router = APIRouter(prefix="/v1", tags=["devices"])

@router.post("/pairing/sessions")
async def create_pairing_session(payload: PairingSessionRequest, user: dict = Depends(require_user)) -> dict:
    code = secrets.token_urlsafe(24)
    expires = datetime.now(timezone.utc) + timedelta(minutes=5)
    settings = get_settings()
    if not settings.supabase_service_role_key:
        raise HTTPException(status_code=503, detail="Cloud database is not configured.")
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(f"{settings.supabase_url.rstrip('/')}/rest/v1/pairing_sessions",
            json={"user_id": user["id"], "code_hash": hash_pairing_code(code), "device_name": payload.device_name, "expires_at": expires.isoformat()},
            headers={"apikey": settings.supabase_service_role_key, "Authorization": f"Bearer {settings.supabase_service_role_key}", "Prefer": "return=minimal"})
    if response.is_error:
        raise HTTPException(status_code=503, detail="Could not create a pairing session.")
    return {"code": code, "expires_at": expires.isoformat(), "instructions": "Enter this code in the TRINETRA agent pairing prompt. It expires in five minutes."}

@router.post("/pairing/exchange")
async def exchange_pairing_code(payload: PairingExchangeRequest) -> dict:
    token = secrets.token_urlsafe(48)
    result = await rpc("consume_pairing_code", {
        "p_code_hash": hash_pairing_code(payload.code),
        "p_device_key": payload.device_key,
        "p_display_name": payload.device_name,
        "p_agent_token_hash": hashlib.sha256(token.encode("utf-8")).hexdigest()})
    if not result.get("device_id"):
        raise HTTPException(status_code=400, detail="Pairing code is invalid, expired, or already used.")
    return {"device_id": result["device_id"], "device_token": token, "device_name": result.get("display_name", payload.device_name)}

@router.get("/devices")
async def list_devices(user: dict = Depends(require_user)) -> list[dict]:
    return await select_rows("devices", {
        "select": "id,device_key,display_name,platform,agent_version,status,last_seen_at,created_at",
        "user_id": f"eq.{user['id']}", "order": "created_at.desc"})

@router.post("/agent/heartbeat")
async def heartbeat(payload: AgentHeartbeat, device: dict = Depends(require_agent)) -> dict:
    state = "online" if payload.online else "offline"
    await update_rows("devices", {"id": f"eq.{device['id']}"}, {
        "agent_version": payload.agent_version, "status": state, "last_seen_at": datetime.now(timezone.utc).isoformat()})
    return {"device_id": device["id"], "status": state}

@router.get("/agent/commands/next", status_code=status.HTTP_204_NO_CONTENT)
async def next_command(device: dict = Depends(require_agent)) -> Response:
    """No remote command execution is enabled in this milestone."""
    return Response(status_code=status.HTTP_204_NO_CONTENT)
