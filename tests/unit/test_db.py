from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

import pytest

from mpt import db
from mpt.errors import DataError

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture
def conn(tmp_path: Path):  # type: ignore[no-untyped-def]
    c = db.connect(tmp_path / "prompts.db")
    db.init_schema(c)
    yield c
    c.close()


def test_init_schema_is_idempotent(tmp_path: Path) -> None:
    c = db.connect(tmp_path / "prompts.db")
    db.init_schema(c)
    db.init_schema(c)  # must not raise
    c.close()


def test_insert_and_fetch_round_trip(conn) -> None:  # type: ignore[no-untyped-def]
    now = datetime(2026, 5, 22, 18, 48, 31, tzinfo=UTC)
    pid = db.insert_prompt(conn, "hola", "contenido", ("email", "work"), now)
    p = db.fetch_prompt(conn, pid)
    assert p.id == pid
    assert p.title == "hola"
    assert p.content == "contenido"
    assert p.tags == ("email", "work")
    assert p.created_at == now


def test_fetch_missing_raises_data_error(conn) -> None:  # type: ignore[no-untyped-def]
    with pytest.raises(DataError):
        db.fetch_prompt(conn, 9999)


def test_list_ordered_desc_by_created_at(conn) -> None:  # type: ignore[no-untyped-def]
    base = datetime(2026, 5, 22, 18, 0, 0, tzinfo=UTC)
    a = db.insert_prompt(conn, "a", "x", (), base)
    b = db.insert_prompt(conn, "b", "x", (), base + timedelta(hours=1))
    rows = db.list_prompts(conn)
    assert [r.id for r in rows] == [b, a]


def test_list_filters_by_tag(conn) -> None:  # type: ignore[no-untyped-def]
    now = datetime(2026, 5, 22, 18, 0, 0, tzinfo=UTC)
    a = db.insert_prompt(conn, "a", "x", ("email",), now)
    db.insert_prompt(conn, "b", "x", ("work",), now)
    rows = db.list_prompts(conn, tag="email")
    assert [r.id for r in rows] == [a]


def test_search_is_case_insensitive(conn) -> None:  # type: ignore[no-untyped-def]
    now = datetime(2026, 5, 22, 18, 0, 0, tzinfo=UTC)
    a = db.insert_prompt(conn, "Resumen ejecutivo", "x", (), now)
    db.insert_prompt(conn, "otro", "sin coincidencia", (), now)
    rows = db.search_prompts(conn, "resumen")
    assert [r.id for r in rows] == [a]


def test_search_matches_content(conn) -> None:  # type: ignore[no-untyped-def]
    now = datetime(2026, 5, 22, 18, 0, 0, tzinfo=UTC)
    a = db.insert_prompt(conn, "x", "contiene la palabra resumen", (), now)
    rows = db.search_prompts(conn, "Resumen")
    assert [r.id for r in rows] == [a]


def test_delete_cascades_prompt_tags(conn) -> None:  # type: ignore[no-untyped-def]
    now = datetime(2026, 5, 22, 18, 0, 0, tzinfo=UTC)
    pid = db.insert_prompt(conn, "x", "y", ("email", "work"), now)
    assert db.delete_prompt(conn, pid) is True
    leftover = conn.execute(
        "SELECT COUNT(*) FROM prompt_tags WHERE prompt_id = ?", (pid,)
    ).fetchone()[0]
    assert leftover == 0


def test_delete_missing_returns_false(conn) -> None:  # type: ignore[no-untyped-def]
    assert db.delete_prompt(conn, 99999) is False
