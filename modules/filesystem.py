"""Restricted filesystem browsing and downloads."""
from __future__ import annotations
from pathlib import Path
import config
from modules.security import resolve_under_root, is_protected


class FilesystemError(Exception):
    pass


def _safe(path_str: str) -> Path:
    try:
        p = resolve_under_root(path_str)
    except ValueError as e:
        raise FilesystemError(str(e)) from e
    if is_protected(p):
        raise FilesystemError("Access to protected path denied.")
    return p


def list_dir(path_str: str = ".") -> str:
    p = _safe(path_str)
    if not p.exists() or not p.is_dir():
        raise FilesystemError("Not a directory.")
    entries = []
    for item in sorted(p.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower())):
        if is_protected(item):
            continue
        kind = "DIR " if item.is_dir() else "FILE"
        size = "" if item.is_dir() else f"  {item.stat().st_size // 1024} KB"
        entries.append(f"{kind} {item.name}{size}")
    return "\n".join(entries) if entries else "(empty)"


def change_dir(current: str, target: str) -> str:
    base = _safe(current)
    if target == "..":
        if base == config.PC_ROOT.resolve():
            return str(config.PC_ROOT)
        return str(base.parent)
    new = _safe(str((base / target).resolve()))
    if not new.is_dir():
        raise FilesystemError("Not a directory.")
    return str(new)


def read_file_bytes(path_str: str) -> bytes:
    p = _safe(path_str)
    if not p.exists() or not p.is_file():
        raise FilesystemError("Not a file.")
    size_mb = p.stat().st_size / (1024 * 1024)
    if size_mb > config.MAX_DOWNLOAD_MB:
        raise FilesystemError(f"File exceeds {config.MAX_DOWNLOAD_MB} MB limit.")
    return p.read_bytes()
