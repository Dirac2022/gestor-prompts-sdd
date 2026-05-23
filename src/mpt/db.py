"""SQLite layer for `mpt`. Pure SQL, no ORM."""

from __future__ import annotations

import sqlite3
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from mpt.errors import DataError, EnvError
from mpt.models import Prompt

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

_SCHEMA = """
CREATE TABLE IF NOT EXISTS prompts (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT    NOT NULL,
    content     TEXT    NOT NULL,
    created_at  TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS tags (
    name        TEXT PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS prompt_tags (
    prompt_id   INTEGER NOT NULL,
    tag_name    TEXT    NOT NULL,
    PRIMARY KEY (prompt_id, tag_name),
    FOREIGN KEY (prompt_id) REFERENCES prompts(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_name)  REFERENCES tags(name)  ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_prompts_created_at ON prompts(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_prompt_tags_tag    ON prompt_tags(tag_name);
"""


def connect(path: Path) -> sqlite3.Connection:
    """Open (and create if missing) the SQLite database."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise EnvError(f"no se pudo crear el directorio {path.parent}: {exc}") from exc
    try:
        conn = sqlite3.connect(path, isolation_level=None)
    except sqlite3.Error as exc:
        raise EnvError(f"no se pudo abrir la base de datos en {path}: {exc}") from exc
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.row_factory = sqlite3.Row
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(_SCHEMA)


def _now_iso(now: datetime) -> str:
    return now.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_iso(raw: str) -> datetime:
    return datetime.strptime(raw, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)


def insert_prompt(
    conn: sqlite3.Connection,
    title: str,
    content: str,
    tags: Iterable[str],
    now: datetime,
) -> int:
    created_at = _now_iso(now)
    cur = conn.execute(
        "INSERT INTO prompts (title, content, created_at) VALUES (?, ?, ?)",
        (title, content, created_at),
    )
    prompt_id = cur.lastrowid
    assert prompt_id is not None
    for tag in tags:
        conn.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", (tag,))
        conn.execute(
            "INSERT INTO prompt_tags (prompt_id, tag_name) VALUES (?, ?)",
            (prompt_id, tag),
        )
    return prompt_id


def _row_to_prompt(row: sqlite3.Row, tags_csv: str) -> Prompt:
    tags = tuple(t for t in tags_csv.split(",") if t) if tags_csv else ()
    return Prompt(
        id=row["id"],
        title=row["title"],
        content=row["content"],
        tags=tags,
        created_at=_parse_iso(row["created_at"]),
    )


def fetch_prompt(conn: sqlite3.Connection, prompt_id: int) -> Prompt:
    row = conn.execute(
        """
        SELECT p.id, p.title, p.content, p.created_at,
               COALESCE(GROUP_CONCAT(pt.tag_name, ','), '') AS tags
          FROM prompts p
          LEFT JOIN prompt_tags pt ON pt.prompt_id = p.id
         WHERE p.id = ?
         GROUP BY p.id
        """,
        (prompt_id,),
    ).fetchone()
    if row is None:
        raise DataError(f"Prompt no encontrado: id={prompt_id}")
    return _row_to_prompt(row, row["tags"])


def list_prompts(conn: sqlite3.Connection, tag: str | None = None) -> list[Prompt]:
    if tag is None:
        rows = conn.execute(
            """
            SELECT p.id, p.title, p.content, p.created_at,
                   COALESCE(GROUP_CONCAT(pt.tag_name, ','), '') AS tags
              FROM prompts p
              LEFT JOIN prompt_tags pt ON pt.prompt_id = p.id
             GROUP BY p.id
             ORDER BY p.created_at DESC, p.id DESC
            """
        ).fetchall()
    else:
        rows = conn.execute(
            """
            SELECT p.id, p.title, p.content, p.created_at,
                   COALESCE(GROUP_CONCAT(pt2.tag_name, ','), '') AS tags
              FROM prompts p
              JOIN prompt_tags pt  ON pt.prompt_id  = p.id AND pt.tag_name = ?
              LEFT JOIN prompt_tags pt2 ON pt2.prompt_id = p.id
             GROUP BY p.id
             ORDER BY p.created_at DESC, p.id DESC
            """,
            (tag,),
        ).fetchall()
    return [_row_to_prompt(r, r["tags"]) for r in rows]


def search_prompts(conn: sqlite3.Connection, needle: str) -> list[Prompt]:
    like = f"%{needle}%"
    rows = conn.execute(
        """
        SELECT p.id, p.title, p.content, p.created_at,
               COALESCE(GROUP_CONCAT(pt.tag_name, ','), '') AS tags
          FROM prompts p
          LEFT JOIN prompt_tags pt ON pt.prompt_id = p.id
         WHERE p.title   LIKE ? COLLATE NOCASE
            OR p.content LIKE ? COLLATE NOCASE
         GROUP BY p.id
         ORDER BY p.created_at DESC, p.id DESC
        """,
        (like, like),
    ).fetchall()
    return [_row_to_prompt(r, r["tags"]) for r in rows]


def delete_prompt(conn: sqlite3.Connection, prompt_id: int) -> bool:
    cur = conn.execute("DELETE FROM prompts WHERE id = ?", (prompt_id,))
    return cur.rowcount > 0
