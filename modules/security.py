"""Authorization, private-chat guard, and filesystem path jail."""
from __future__ import annotations
import os
from pathlib import Path
import config


def is_authorized(update) -> bool:
    user = getattr(update, "effective_user", None)
    return bool(user and user.id == config.AUTHORIZED_USER_ID)


def is_private_chat(update) -> bool:
    chat = getattr(update, "effective_chat", None)
    return bool(chat and chat.type == "private")


def resolve_under_root(candidate: str | Path) -> Path:
    """Resolve a path and ensure it stays inside PC_ROOT (traversal + symlink safe)."""
    root = config.PC_ROOT.resolve()
    target = (root / candidate).resolve() if not Path(candidate).is_absolute() else Path(candidate).resolve()
    if root != target and root not in target.parents:
        raise ValueError("Path escapes PC_ROOT")
    # Reject symlinks / junctions that point outside root
    if target.exists() and target.is_symlink():
        real = target.resolve()
        if root != real and root not in real.parents:
            raise ValueError("Symlink escapes PC_ROOT")
    return target


def is_protected(path: Path) -> bool:
    """Block access to .env, config.py, bot.py, modules/, tests/, .venv/."""
    protected_names = {".env", "config.py", "bot.py", ".gitignore", "requirements.txt"}
    root = config.PC_ROOT.resolve()
    try:
        rel = path.resolve().relative_to(root)
    except ValueError:
        return True
    parts = set(rel.parts)
    if parts & {"modules", "tests", ".venv", ".git"}:
        return True
    return rel.name in protected_names
