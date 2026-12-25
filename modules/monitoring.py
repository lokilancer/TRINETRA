"""System, desktop, process, drive, and Wi-Fi monitoring."""
from __future__ import annotations
import platform
import shutil
import subprocess
import time
import psutil

try:
    import mss  # optional; only needed for screenshots
except ImportError:  # pragma: no cover
    mss = None


_BOOT_TIME = psutil.boot_time()


def get_system_info() -> str:
    cpu = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage(str(psutil.disk_partitions()[0].mountpoint)) if psutil.disk_partitions() else None
    lines = [
        f"OS:        {platform.system()} {platform.release()} ({platform.version()})",
        f"Machine:   {platform.node()}",
        f"CPU:       {cpu:.1f}%  ({psutil.cpu_count(logical=True)} logical cores)",
        f"RAM:       {mem.percent:.1f}%  ({mem.used // (1024**2)} MB / {mem.total // (1024**2)} MB)",
    ]
    if disk:
        lines.append(f"System:    {disk.percent:.1f}% used  ({disk.free // (1024**2)} MB free)")
    try:
        bat = psutil.sensors_battery()
        if bat:
            plug = "plugged in" if bat.power_plugged else "on battery"
            lines.append(f"Battery:   {bat.percent:.0f}% ({plug})")
    except (AttributeError, NotImplementedError):
        pass
    uptime = int(time.time() - _BOOT_TIME)
    h, rem = divmod(uptime, 3600)
    m, s = divmod(rem, 60)
    lines.append(f"Uptime:    {h}h {m}m {s}s")
    return "\n".join(lines)


def get_status() -> str:
    return (
        f"TRINETRA online\n"
        f"Host: {platform.node()}\n"
        f"CPU:  {psutil.cpu_percent(interval=0.2):.1f}%\n"
        f"RAM:  {psutil.virtual_memory().percent:.1f}%"
    )


def capture_screenshot() -> bytes | None:
    """Return PNG bytes of the primary desktop, or None if unavailable."""
    if mss is None:
        raise RuntimeError("mss is not installed; pip install mss")
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        shot = sct.grab(monitor)
        return mss.tools.to_png(shot.rgb, shot.size)


# --- New: read-only process monitor ---
def get_top_processes(limit: int = 10) -> str:
    """Read-only top-N processes by CPU. No kill capability."""
    for p in psutil.process_iter(["pid", "cpu_percent"]):
        try:
            p.cpu_percent(interval=None)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    procs = []
    for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
        try:
            procs.append(p.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    procs.sort(key=lambda x: x.get("cpu_percent") or 0, reverse=True)
    lines = ["PID    NAME                 CPU%   MEM%"]
    for p in procs[:limit]:
        name = (p.get("name") or "?")[:20]
        lines.append(
            f"{p['pid']:<6} {name:<20} "
            f"{p.get('cpu_percent') or 0:<6.1f} {p.get('memory_percent') or 0:<6.1f}"
        )
    return "```\n" + "\n".join(lines) + "\n```"


# --- New: drive information ---
def get_drive_info() -> str:
    lines = ["DRIVE  FS        TOTAL     USED      FREE      USE%"]
    for part in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(part.mountpoint)
        except (PermissionError, OSError):
            continue
        total_gb = usage.total / (1024 ** 3)
        used_gb = usage.used / (1024 ** 3)
        free_gb = usage.free / (1024 ** 3)
        lines.append(
            f"{part.mountpoint:<6} {part.fstype:<9} "
            f"{total_gb:<8.1f}GB {used_gb:<8.1f}GB "
            f"{free_gb:<8.1f}GB {usage.percent:<5.1f}%"
        )
    if len(lines) == 1:
        return "No drives accessible."
    return "```\n" + "\n".join(lines) + "\n```"


# --- New: Wi-Fi info ---
def get_wifi_info() -> str:
    if platform.system() != "Windows":
        return "Wi-Fi info is Windows-only."
    try:
        out = subprocess.run(
            ["netsh", "wlan", "show", "interfaces"],
            capture_output=True, text=True, timeout=10, shell=False,
        ).stdout
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError) as e:
        return f"Wi-Fi query failed: {e}"
    keep = ("SSID", "State", "Signal", "Radio type", "Authentication",
            "Receive rate", "Transmit rate")
    lines = [ln.strip() for ln in out.splitlines()
             if any(ln.strip().startswith(k) for k in keep)]
    if not lines:
        return "No Wi-Fi interface information available."
    return "```\n" + "\n".join(lines) + "\n```"
