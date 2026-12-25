"""Append-only activity log. Path is restricted under PC_ROOT."""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
import config


def _safe_log_path() -> Path:
    root = Path(config.PC_ROOT).resolve()
    path = (root / config.ACTIVITY_LOG_PATH).resolve()
    if root not in path.parents and path != root:
        raise ValueError("Activity log path escapes PC_ROOT")
    return path


def record(user_id: int, command: str) -> None:
    if not config.ENABLE_ACTIVITY_LOG:
        return
    try:
        path = _safe_log_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with path.open("a", encoding="utf-8") as f:
            f.write(f"{ts}\t{user_id}\t{command}\n")
    except (OSError, ValueError):
        pass


def tail(limit: int = 50) -> str:
    if not config.ENABLE_ACTIVITY_LOG:
        return "📝 Activity logging is disabled."
    try:
        path = _safe_log_path()
        if not path.exists():
            return "📝 No activity yet."
        lines = path.read_text(encoding="utf-8").splitlines()[-limit:]
        if not lines:
            return "📝 No activity yet."
        rows = []
        for ln in lines:
            parts = ln.split("\t", 2)
            if len(parts) == 3:
                ts, uid, cmd = parts
                rows.append(f"<code>{ts[:19]}</code>  <code>{cmd}</code>")
            else:
                rows.append(f"<code>{ln}</code>")
        return "📝 <b>Activity Log</b> (last {} entries)\n\n".format(len(rows)) + "\n".join(rows)
    except (OSError, ValueError) as e:
        return f"📝 Log read error: {e}"
