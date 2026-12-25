import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


def _bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).strip().lower() in ("1", "true", "yes", "on")


# --- Core ---
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
AUTHORIZED_USER_ID = int(os.getenv("AUTHORIZED_USER_ID", "0") or "0")
PC_ROOT = Path(os.getenv("PC_ROOT", r"C:\TRINETRA-DATA")).resolve()
MAX_DOWNLOAD_MB = int(os.getenv("MAX_DOWNLOAD_MB", "50"))

# --- Existing toggles ---
ENABLE_SCREENSHOTS = _bool("ENABLE_SCREENSHOTS")
ENABLE_SHUTDOWN = _bool("ENABLE_SHUTDOWN")
ENABLE_HIBERNATE = _bool("ENABLE_HIBERNATE")

# --- Extended features ---
ENABLE_PROCESS_MONITOR = _bool("ENABLE_PROCESS_MONITOR")
ENABLE_DRIVE_INFO = _bool("ENABLE_DRIVE_INFO")
ENABLE_WIFI_INFO = _bool("ENABLE_WIFI_INFO")
ENABLE_VOLUME_CONTROL = _bool("ENABLE_VOLUME_CONTROL")
ENABLE_BRIGHTNESS_CONTROL = _bool("ENABLE_BRIGHTNESS_CONTROL")
ENABLE_ACTIVITY_LOG = _bool("ENABLE_ACTIVITY_LOG")
ENABLE_AUTO_START = _bool("ENABLE_AUTO_START")

# --- New tunables ---
PROCESS_LIST_LIMIT = int(os.getenv("PROCESS_LIST_LIMIT", "10"))
ACTIVITY_LOG_PATH = Path(os.getenv("ACTIVITY_LOG_PATH", "activity.log"))
SCREENSHOT_INTERVAL_SECONDS = int(os.getenv("SCREENSHOT_INTERVAL_SECONDS", "60"))
