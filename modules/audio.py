"""Volume control — explicit allowlisted actions only."""
from __future__ import annotations
import platform

ALLOWED_ACTIONS = {"up", "down", "mute", "unmute", "set"}


def _get_volume_interface():
    from pycaw.pycaw import AudioUtilities
    devices = AudioUtilities.GetSpeakers()
    # Newer pycaw: devices is an AudioDevice with .EndpointVolume directly
    if hasattr(devices, "EndpointVolume"):
        return devices.EndpointVolume
    # Older pycaw: needs Activate()
    from ctypes import cast, POINTER
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import IAudioEndpointVolume
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    return cast(interface, POINTER(IAudioEndpointVolume))


def handle_volume(action: str, value: int | None = None) -> str:
    if platform.system() != "Windows":
        return "Volume control is Windows-only."
    if action not in ALLOWED_ACTIONS:
        return f"Unsupported action: {action}"
    try:
        endpoint = _get_volume_interface()
        if action == "mute":
            endpoint.SetMute(1, None); return "Muted."
        if action == "unmute":
            endpoint.SetMute(0, None); return "Unmuted."
        if action == "up":
            cur = endpoint.GetMasterVolumeLevelScalar()
            endpoint.SetMasterVolumeLevelScalar(min(1.0, cur + 0.1), None)
            return f"Volume up → {int(min(1.0, cur + 0.1) * 100)}%"
        if action == "down":
            cur = endpoint.GetMasterVolumeLevelScalar()
            endpoint.SetMasterVolumeLevelScalar(max(0.0, cur - 0.1), None)
            return f"Volume down → {int(max(0.0, cur - 0.1) * 100)}%"
        if action == "set":
            if value is None or not (0 <= value <= 100):
                return "Usage: /volume set <0-100>"
            endpoint.SetMasterVolumeLevelScalar(value / 100.0, None)
            return f"Volume set to {value}%."
    except Exception as e:  # noqa: BLE001
        return f"Volume control error: {e}"
    return "No action taken."
