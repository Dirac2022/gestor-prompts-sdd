from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

from mpt import db

if TYPE_CHECKING:
    from pathlib import Path


def _seed_multiple(tmp_db_path: Path) -> None:
    conn = db.connect(tmp_db_path)
    db.init_schema(conn)
    base = datetime(2026, 5, 22, 10, 0, 0, tzinfo=UTC)
    db.insert_prompt(conn, "antiguo", "x", ("email",), base)
    db.insert_prompt(conn, "intermedio", "y", ("work",), base + timedelta(hours=1))
    db.insert_prompt(conn, "reciente", "z", ("email", "work"), base + timedelta(hours=2))
    conn.close()


def test_list_empty_db(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    result = run_mpt("list")
    assert result.exit_code == 0
    assert "No hay prompts guardados" in result.stdout


def test_list_orders_desc_by_creation(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    _seed_multiple(tmp_db_path)
    result = run_mpt("list")
    assert result.exit_code == 0
    lines = result.stdout.splitlines()
    # header + 3 rows
    assert len(lines) == 4
    assert "ID" in lines[0]
    # most recent first
    assert "reciente" in lines[1]
    assert "intermedio" in lines[2]
    assert "antiguo" in lines[3]


def test_list_filter_by_tag(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    _seed_multiple(tmp_db_path)
    result = run_mpt("list", "--tag", "email")
    assert result.exit_code == 0
    assert "antiguo" in result.stdout
    assert "reciente" in result.stdout
    assert "intermedio" not in result.stdout


def test_list_json_with_results(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    _seed_multiple(tmp_db_path)
    result = run_mpt("list", "--json")
    assert result.exit_code == 0
    payload = json.loads(result.stdout.strip())
    titles = [p["title"] for p in payload["prompts"]]
    assert titles == ["reciente", "intermedio", "antiguo"]


def test_list_json_empty_array(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    result = run_mpt("list", "--json")
    assert result.exit_code == 0
    payload = json.loads(result.stdout.strip())
    assert payload == {"prompts": []}


def test_list_filter_with_no_matches(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    _seed_multiple(tmp_db_path)
    result = run_mpt("list", "--tag", "nonexistent")
    assert result.exit_code == 0
    assert "No hay prompts" in result.stdout
