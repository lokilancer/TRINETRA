"""Restricted file browsing and download helpers."""
from pathlib import Path
from .security import validate_path, is_sensitive_path, safe_child_paths, PathSecurityError


def current_directory(root: Path, stored_relative: str) -> Path:
    base = root
    if stored_relative:
        base = validate_path(root, root, stored_relative)
    if not base.exists() or not base.is_dir():
        return root
    return base


def list_directory(root: Path, directory: Path) -> list[Path]:
    checked = validate_path(root, root, str(directory))
    if is_sensitive_path(root, checked):
        raise PathSecurityError("Access to that folder is blocked.")
    if not checked.is_dir():
        raise NotADirectoryError("That location is not a folder.")
    return safe_child_paths(root, checked)


def change_directory(root: Path, current: Path, requested: str) -> Path:
    if requested == "..":
        if current == root:
            return root
        parent = validate_path(root, current, "..")
        return parent if parent.is_dir() else root
    target = validate_path(root, current, requested)
    if not target.exists():
        raise FileNotFoundError("Folder not found.")
    if not target.is_dir():
        raise NotADirectoryError("That location is not a folder.")
    if is_sensitive_path(root, target):
        raise PathSecurityError("Access to that folder is blocked.")
    return target


def file_for_download(root: Path, current: Path, requested: str, max_bytes: int) -> Path:
    target = validate_path(root, current, requested)
    if is_sensitive_path(root, target):
        raise PathSecurityError("That file is protected.")
    if not target.exists():
        raise FileNotFoundError("File not found.")
    if not target.is_file():
        raise IsADirectoryError("That path is a folder, not a file.")
    size = target.stat().st_size
    if size > max_bytes:
        raise ValueError(f"File is too large. Maximum download size is {max_bytes // (1024 * 1024)} MB.")
    return target
