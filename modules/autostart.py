"""Optional Windows auto-start via the per-user Startup folder (no registry)."""
from __future__ import annotations
import os
import platform
import sys
from pathlib import Path


def _startup_dir() -> Path:
    appdata = os.getenv("APPDATA")
    if not appdata:
        raise RuntimeError("APPDATA not set")
    return Path(appdata) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"


def status() -> str:
    if platform.system() != "Windows":
        return "Auto-start is Windows-only."
    shortcut = _startup_dir() / "TRINETRA.cmd"
    return "Auto-start: ENABLED" if shortcut.exists() else "Auto-start: disabled"


def enable(project_dir: Path) -> str:
    if platform.system() != "Windows":
        return "Auto-start is Windows-only."
    try:
        startup = _startup_dir()
        startup.mkdir(parents=True, exist_ok=True)
        cmd = startup / "TRINETRA.cmd"
        cmd.write_text(
            f'@echo off\r\ncd /d "{project_dir}"\r\n'
            f'"{sys.executable}" "{project_dir / "bot.py"}"\r\n',
            encoding="utf-8",
        )
        return f"Auto-start enabled at {cmd}"
    except OSError as e:
        return f"Auto-start enable failed: {e}"


def disable() -> str:
    if platform.system() != "Windows":
        return "Auto-start is Windows-only."
    cmd = _startup_dir() / "TRINETRA.cmd"
    try:
        if cmd.exists():
            cmd.unlink()
            return "Auto-start disabled."
        return "Auto-start was not enabled."
    except OSError as e:
        return f"Auto-start disable failed: {e}"
