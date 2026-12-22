"""Confirmed Windows power actions."""
import platform
import subprocess


def perform_power_action(action: str) -> None:
    if platform.system() != "Windows":
        raise RuntimeError("Power management is supported only on Windows.")

    if action == "shutdown":
        command = ["shutdown.exe", "/s", "/t", "0"]
    elif action == "hibernate":
        command = ["shutdown.exe", "/h"]
    else:
        raise ValueError("Unsupported power action.")

    # No shell and no user-controlled command arguments.
    subprocess.run(command, check=True, shell=False, capture_output=True, text=True)
