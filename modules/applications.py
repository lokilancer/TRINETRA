"""Strict application allowlist."""
import subprocess
import platform


APPLICATIONS = {
    "notepad": ["notepad.exe"],
    "calc": ["calc.exe"],
}


def launch_application(name: str) -> str:
    key = name.strip().casefold()
    if key not in APPLICATIONS:
        return "Application not allowed. Available: notepad, calc."
    if platform.system() != "Windows":
        return "Application launching is supported only on Windows."
    try:
        subprocess.Popen(APPLICATIONS[key], shell=False, close_fds=True)
        return f"Started {key}."
    except OSError:
        return f"Could not start {key}. Check that it is available on this PC."
