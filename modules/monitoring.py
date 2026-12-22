"""System information helpers."""
from datetime import timedelta
import os
import psutil
import platform
import time


_BOOT_TIME = psutil.boot_time()


def system_summary() -> str:
    cpu = psutil.cpu_percent(interval=0.5)
    memory = psutil.virtual_memory()
    system_drive = os.environ.get("SystemDrive", "C:") + "\\"
    disk = psutil.disk_usage(system_drive)
    battery = psutil.sensors_battery()

    uptime = timedelta(seconds=max(0, int(time.time() - _BOOT_TIME)))
    battery_text = "Not detected"
    if battery is not None:
        battery_text = f"{battery.percent:.0f}%"
        if battery.power_plugged:
            battery_text += " (charging)"

    return (
        f"💻 **{platform.node()}**\n"
        f"OS: {platform.system()} {platform.release()}\n"
        f"CPU usage: {cpu:.1f}%\n"
        f"RAM: {memory.percent:.1f}% used "
        f"({memory.used // (1024**3)} / {memory.total // (1024**3)} GB)\n"
        f"System drive usage: {disk.percent:.1f}%\n"
        f"Battery: {battery_text}\n"
        f"Uptime: {uptime}"
    )
