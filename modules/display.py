"""Brightness control — 0..100, Windows-only."""
from __future__ import annotations
import platform


def handle_brightness(value: int | None) -> str:
    if platform.system() != "Windows":
        return "Brightness control is Windows-only."
    if value is None or not (0 <= value <= 100):
        return "Usage: /brightness <0-100>"
    try:
        import screen_brightness_control as sbc
        sbc.set_brightness(value)
        return f"Brightness set to {value}%."
    except Exception as e:  # noqa: BLE001
        return f"Brightness error: {e}"
