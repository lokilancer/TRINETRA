
"""Environment-backed configuration for TRINETRA."""
from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    bot_token: str
    authorized_user_id: int
    pc_root: Path
    max_download_mb: int = 20
    enable_screenshots: bool = True
    enable_shutdown: bool = False
    enable_hibernate: bool = False


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def load_settings() -> Settings:
    load_dotenv()

    token = os.getenv("BOT_TOKEN", "").strip()
    user_id_raw = os.getenv("AUTHORIZED_USER_ID", "").strip()
    root_raw = os.getenv("PC_ROOT", "").strip()

    if not token:
        raise RuntimeError("BOT_TOKEN is missing. Copy .env.example to .env and configure it.")
    if not user_id_raw.isdigit():
        raise RuntimeError("AUTHORIZED_USER_ID must be a numeric Telegram user ID.")
    if not root_raw:
        raise RuntimeError("PC_ROOT is missing. Set it to the folder this bot may access.")

    try:
        max_download_mb = int(os.getenv("MAX_DOWNLOAD_MB", "20"))
    except ValueError as exc:
        raise RuntimeError("MAX_DOWNLOAD_MB must be a whole number.") from exc

    if not 1 <= max_download_mb <= 50:
        raise RuntimeError("MAX_DOWNLOAD_MB must be between 1 and 50.")

    root = Path(root_raw).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise RuntimeError(f"PC_ROOT does not exist or is not a directory: {root}")

    return Settings(
        bot_token=token,
        authorized_user_id=int(user_id_raw),
        pc_root=root,
        max_download_mb=max_download_mb,
        enable_screenshots=_env_bool("ENABLE_SCREENSHOTS", True),
        enable_shutdown=_env_bool("ENABLE_SHUTDOWN", False),
        enable_hibernate=_env_bool("ENABLE_HIBERNATE", False),
    )
