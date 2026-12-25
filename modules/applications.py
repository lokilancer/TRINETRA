"""Strict allowlist application launcher. No shell=True."""
from __future__ import annotations
import platform
import subprocess

ALLOWLIST = {
    "notepad": ["notepad.exe"],
    "calc": ["calc.exe"],
}


def launch(name: str) -> str:
    key = name.strip().lower()
    if key not in ALLOWLIST:
        return f"Application '{name}' is not on the allowlist."
    if platform.system() != "Windows":
        return "Application launching is Windows-only."
    try:
        subprocess.Popen(ALLOWLIST[key], shell=False)
        return f"Launched {key}."
    except OSError as e:
        return f"Launch failed: {e}"
