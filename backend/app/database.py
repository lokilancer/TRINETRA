"""Server-only Supabase REST helpers."""
import httpx
from fastapi import HTTPException
from .config import get_settings

def _settings():
    settings = get_settings()
    if not settings.supabase_url or not settings.supabase_service_role_key:
        raise HTTPException(status_code=503, detail="Cloud database is not configured.")
    return settings

async def select_rows(table: str, params: dict[str, str]) -> list[dict]:
    settings = _settings()
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(f"{settings.supabase_url.rstrip('/')}/rest/v1/{table}", params=params,
            headers={"apikey": settings.supabase_service_role_key, "Authorization": f"Bearer {settings.supabase_service_role_key}"})
    if response.is_error:
        raise HTTPException(status_code=503, detail="Cloud database request failed.")
    return response.json()

async def update_rows(table: str, params: dict[str, str], values: dict) -> None:
    settings = _settings()
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.patch(f"{settings.supabase_url.rstrip('/')}/rest/v1/{table}", params=params, json=values,
            headers={"apikey": settings.supabase_service_role_key, "Authorization": f"Bearer {settings.supabase_service_role_key}", "Prefer": "return=minimal"})
    if response.is_error:
        raise HTTPException(status_code=503, detail="Cloud database update failed.")

async def rpc(name: str, payload: dict) -> dict:
    settings = _settings()
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(f"{settings.supabase_url.rstrip('/')}/rest/v1/rpc/{name}", json=payload,
            headers={"apikey": settings.supabase_service_role_key, "Authorization": f"Bearer {settings.supabase_service_role_key}"})
    if response.is_error:
        raise HTTPException(status_code=400, detail="Pairing code is invalid, expired, or already used.")
    data = response.json()
    return data if isinstance(data, dict) else (data[0] if data else {})
