"""Helpers shared across command modules."""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING

from mpt import db
from mpt.config import resolve_db_path

if TYPE_CHECKING:
    import argparse
    import sqlite3
    from collections.abc import Iterator


def _path_from_args(args: argparse.Namespace) -> Path:
    if getattr(args, "db_path", None):
        return Path(args.db_path).expanduser()
    return resolve_db_path()


@contextmanager
def open_conn(args: argparse.Namespace) -> Iterator[sqlite3.Connection]:
    path = _path_from_args(args)
    conn = db.connect(path)
    db.init_schema(conn)
    try:
        yield conn
    finally:
        conn.close()
