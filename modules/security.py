"""Filesystem boundary checks for TRINETRA.

This module deliberately rejects symlinks and Windows junctions anywhere in a
requested path. It is a conservative path-based defence, not a kernel-level
sandbox: another local process with write access could still race a check and
an operation. Keep the project root writable only by trusted Windows accounts.
"""
from pathlib import Path
import os


class PathSecurityError(ValueError):
    """Raised when a requested path is outside the configured root."""


SENSITIVE_PARTS = {
    ".env",
    ".env.example",
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "logs",
}


def _is_link_or_junction(path: Path) -> bool:
    try:
        if path.is_symlink():
            return True
        # Path.is_junction() is available in Python 3.12 on Windows.
        is_junction = getattr(path, "is_junction", None)
        return bool(is_junction and is_junction())
    except (OSError, PermissionError):
        return True


def _is_within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def validate_path(root: Path, base: Path, user_path: str = "") -> Path:
    """Resolve a user path and ensure it remains within root.

    Absolute paths are accepted only when they resolve under root. Relative
    paths are resolved from base. Existing symlinks/junctions in every path
    component are rejected, even if they point back inside root.
    """
    if not isinstance(user_path, str):
        raise PathSecurityError("Invalid path.")
    raw = user_path.strip()
    if "\x00" in raw:
        raise PathSecurityError("Invalid path.")
    if raw in {"", "."}:
        candidate = base
    else:
        supplied = Path(raw)
        candidate = supplied if supplied.is_absolute() else base / supplied

    try:
        root_resolved = root.resolve(strict=True)
        # Check the normalized lexical path first so an in-root symlink or
        # junction is rejected before resolve() hides that path component.
        lexical = Path(os.path.abspath(candidate))
        lexical_root = Path(os.path.abspath(root_resolved))
        if not _is_within(lexical, lexical_root):
            raise PathSecurityError("Access denied: that path is outside the permitted folder.")
        lexical_relative = lexical.relative_to(lexical_root)
        current = lexical_root
        for part in lexical_relative.parts:
            current = current / part
            if _is_link_or_junction(current):
                raise PathSecurityError(
                    "Access denied: symlinks and junctions are not permitted."
                )
        resolved = candidate.resolve(strict=False)
    except PathSecurityError:
        raise
    except (OSError, RuntimeError) as exc:
        raise PathSecurityError("That path cannot be resolved.") from exc

    if not _is_within(resolved, root_resolved):
        raise PathSecurityError("Access denied: that path is outside the permitted folder.")

    return resolved


def is_sensitive_path(root: Path, target: Path) -> bool:
    """Return True if any component matches a protected configuration/runtime name."""
    try:
        relative = target.relative_to(root.resolve())
    except ValueError:
        return True
    return any(part.casefold() in SENSITIVE_PARTS for part in relative.parts)


def safe_child_paths(root: Path, directory: Path) -> list[Path]:
    """Return visible, validated children only; skip links and sensitive entries."""
    children: list[Path] = []
    try:
        entries = list(directory.iterdir())
    except OSError:
        raise

    for entry in entries:
        try:
            checked = validate_path(root, directory, entry.name)
            if is_sensitive_path(root, checked):
                continue
            if _is_link_or_junction(entry):
                continue
            children.append(checked)
        except (PathSecurityError, OSError, PermissionError):
            continue

    return sorted(children, key=lambda p: (not p.is_dir(), p.name.casefold()))
