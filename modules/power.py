"""Power actions with request/confirm workflow."""
from __future__ import annotations
import platform
import subprocess

_pending: dict[int, str] = {}


def request_action(user_id: int, action: str) -> str:
    if action not in ("shutdown", "hibernate"):
        return "Unknown power action."
    _pending[user_id] = action
    return f"Confirm {action} with /confirm_{action} (or /cancel_power)."


def confirm_action(user_id: int, action: str) -> str:
    if _pending.get(user_id) != action:
        return f"No pending {action} request."
    _pending.pop(user_id, None)
    if platform.system() != "Windows":
        return "Power actions are Windows-only."
    cmd = ["shutdown", "/s", "/t", "0"] if action == "shutdown" else ["shutdown", "/h"]
    try:
        subprocess.run(cmd, shell=False, check=False, timeout=10)
        return f"{action.capitalize()} initiated."
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"{action.capitalize()} failed: {e}"


def cancel(user_id: int) -> str:
    if _pending.pop(user_id, None):
        return "Pending power action cancelled."
    return "No pending power action."
