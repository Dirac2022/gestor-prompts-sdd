"""Resolve where the SQLite database file lives."""

from __future__ import annotations

import os
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping

DB_FILENAME = "prompts.db"
APP_DIR = "mpt"


def resolve_db_path(env: Mapping[str, str] | None = None) -> Path:
    """Return the resolved DB path.

    Precedence:
      1. MPT_DB_PATH env var (absolute or relative path used as-is).
      2. $XDG_CONFIG_HOME/mpt/prompts.db when XDG_CONFIG_HOME is set.
      3. ~/.config/mpt/prompts.db (default).

    The directory is NOT created here — the caller does it when opening
    the connection.
    """
    environ: Mapping[str, str] = env if env is not None else os.environ
    override = environ.get("MPT_DB_PATH")
    if override:
        return Path(override).expanduser()
    xdg = environ.get("XDG_CONFIG_HOME")
    base = Path(xdg).expanduser() if xdg else Path.home() / ".config"
    return base / APP_DIR / DB_FILENAME
