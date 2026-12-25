"""Outbound-only heartbeat agent. It does not execute remote commands."""
import asyncio
import logging
import os
import platform
import socket

import httpx
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("trinetra.agent")


def required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"{name} is required. Configure agent/.env.")
    return value


async def run() -> None:
    if platform.system() != "Windows":
        raise RuntimeError("TRINETRA agent currently supports Windows only.")
    api_url = required_env("TRINETRA_API_URL").rstrip("/")
    token = required_env("TRINETRA_AGENT_TOKEN")
    device_id = required_env("TRINETRA_DEVICE_ID")
    device_name = os.getenv("TRINETRA_DEVICE_NAME", socket.gethostname()).strip()
    interval = max(10, int(os.getenv("TRINETRA_HEARTBEAT_SECONDS", "20")))
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "device_id": device_id,
        "device_name": device_name,
        "agent_version": "0.1.0",
        "platform": "windows",
        "online": True,
    }
    delay = 2
    async with httpx.AsyncClient(
        base_url=api_url,
        headers=headers,
        timeout=httpx.Timeout(10.0, connect=5.0),
        follow_redirects=False,
    ) as client:
        while True:
            try:
                response = await client.post("/v1/agent/heartbeat", json=payload)
                response.raise_for_status()
                logger.info("Connected to TRINETRA API as %s.", device_id)
                queue_response = await client.get("/v1/agent/commands/next")
                queue_response.raise_for_status()
                delay = 2
                await asyncio.sleep(interval)
            except (httpx.HTTPError, OSError) as exc:
                logger.warning("Cloud connection unavailable: %s", exc)
                await asyncio.sleep(delay)
                delay = min(delay * 2, 60)


if __name__ == "__main__":
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        logger.info("Agent stopped by local user.")
