"""Outbound-only Windows agent using a unique per-device credential."""
import asyncio
import logging
import os
import platform
import keyring
import httpx
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("trinetra.agent")

async def run() -> None:
    if platform.system() != "Windows":
        raise RuntimeError("TRINETRA agent currently supports Windows only.")
    api_url = os.getenv("TRINETRA_API_URL", "").strip().rstrip("/")
    device_id = os.getenv("TRINETRA_DEVICE_ID", "").strip()
    if not api_url or not device_id:
        raise RuntimeError("Set TRINETRA_API_URL and TRINETRA_DEVICE_ID in agent/.env.")
    if not api_url.startswith("https://") and not api_url.startswith("http://127.0.0.1"):
        raise RuntimeError("Use HTTPS for cloud connections; HTTP is allowed only on loopback.")
    token = keyring.get_password("TRINETRA", device_id)
    if not token:
        raise RuntimeError("No device credential found. Run py pair.py first.")
    interval = max(10, int(os.getenv("TRINETRA_HEARTBEAT_SECONDS", "20")))
    headers = {"Authorization": f"Bearer {token}"}
    delay = 2
    async with httpx.AsyncClient(base_url=api_url, headers=headers, timeout=httpx.Timeout(10.0, connect=5.0), follow_redirects=False) as client:
        while True:
            try:
                response = await client.post("/v1/agent/heartbeat", json={"agent_version": "0.2.0", "online": True})
                response.raise_for_status()
                await client.get("/v1/agent/commands/next")
                logger.info("Secure heartbeat OK for device %s.", device_id)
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
