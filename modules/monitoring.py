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
        "🖥️ <b>System Information</b>",
        "",
        f"<b>OS</b>        <code>{platform.system()} {platform.release()}</code>",
        f"<b>Build</b>     <code>{platform.version()}</code>",
        f"<b>Machine</b>   <code>{platform.node()}</code>",
        f"<b>CPU</b>       <code>{cpu:.1f}%</code>  ({psutil.cpu_count(logical=True)} logical cores)",
        f"<b>RAM</b>       <code>{mem.percent:.1f}%</code>  ({mem.used // (1024**2)} MB / {mem.total // (1024**2)} MB)",
    ]
    if disk:
        lines.append(f"<b>System</b>    <code>{disk.percent:.1f}%</code> used  ({disk.free // (1024**2)} MB free)")
    try:
        bat = psutil.sensors_battery()
        if bat:
            plug = "plugged in" if bat.power_plugged else "on battery"
            lines.append(f"<b>Battery</b>   <code>{bat.percent:.0f}%</code> ({plug})")
    except (AttributeError, NotImplementedError):
        pass
    uptime = int(time.time() - _BOOT_TIME)
    h, rem = divmod(uptime, 3600)
    m, s = divmod(rem, 60)
    lines.append(f"<b>Uptime</b>    <code>{h}h {m}m {s}s</code>")
    return "\n".join(lines)


def get_status() -> str:
    return (
        "🟢 <b>TRINETRA online</b>\n"
        f"🖥️ Host: <code>{platform.node()}</code>\n"
        f"⚡ CPU:  <code>{psutil.cpu_percent(interval=0.2):.1f}%</code>\n"
        f"🧠 RAM:  <code>{psutil.virtual_memory().percent:.1f}%</code>"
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
    """Read-only top-N processes by memory. No kill capability."""
    procs = []
    for p in psutil.process_iter(["pid", "name", "memory_percent"]):
        try:
            procs.append(p.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    procs.sort(key=lambda x: x.get("memory_percent") or 0, reverse=True)
    rows = [
        f"<code>{'PID':<7}{'NAME':<20}{'MEM%':>6}</code>",
        f"<code>{'-'*7}{'-'*20}{'-'*6}</code>",
    ]
    for p in procs[:limit]:
        name = (p.get("name") or "?")[:18]
        rows.append(
            f"<code>{p['pid']:<7}{name:<20}{p.get('memory_percent') or 0:>6.1f}</code>"
        )
    return "⚙️ <b>Top Processes (by memory)</b>\n\n" + "\n".join(rows)


# --- New: drive information ---
def get_drive_info() -> str:
    rows = [
        f"<code>{'DRIVE':<7}{'FS':<7}{'TOTAL':>8}{'USED':>8}{'FREE':>8}{'USE%':>6}</code>",
        f"<code>{'-'*7}{'-'*7}{'-'*8}{'-'*8}{'-'*8}{'-'*6}</code>",
    ]
    for part in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(part.mountpoint)
        except (PermissionError, OSError):
            continue
        total_gb = usage.total / (1024 ** 3)
        used_gb = usage.used / (1024 ** 3)
        free_gb = usage.free / (1024 ** 3)
        rows.append(
            f"<code>{part.mountpoint:<7}{part.fstype:<7}"
            f"{total_gb:>6.1f}GB{used_gb:>6.1f}GB{free_gb:>6.1f}GB{usage.percent:>5.1f}%</code>"
        )
    if len(rows) == 2:
        return "💾 No drives accessible."
    return "💾 <b>Drive Information</b>\n\n" + "\n".join(rows)


# --- New: Wi-Fi info ---
def get_wifi_info() -> str:
    if platform.system() != "Windows":
        return "📶 Wi-Fi info is Windows-only."
    try:
        out = subprocess.run(
            ["netsh", "wlan", "show", "interfaces"],
            capture_output=True, text=True, timeout=10, shell=False,
        ).stdout
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError) as e:
        return f"📶 Wi-Fi query failed: {e}"
    keep = ("SSID", "State", "Signal", "Radio type", "Authentication",
            "Receive rate", "Transmit rate")
    lines = [ln.strip() for ln in out.splitlines()
             if any(ln.strip().startswith(k) for k in keep)]
    if not lines:
        return "📶 No Wi-Fi interface information available."
    body = "\n".join(f"<code>{ln}</code>" for ln in lines)
    return "📶 <b>Wi-Fi</b>\n\n" + body
