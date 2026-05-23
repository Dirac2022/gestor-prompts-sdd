from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from mpt import db

if TYPE_CHECKING:
    from pathlib import Path


def _seed(tmp_db_path: Path) -> int:
    conn = db.connect(tmp_db_path)
    db.init_schema(conn)
    pid = db.insert_prompt(
        conn,
        "saludo",
        "contenido",
        ("email",),
        datetime(2026, 5, 22, 18, 48, 31, tzinfo=UTC),
    )
    conn.close()
    return pid


def test_delete_cancels_on_negative_answer(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    pid = _seed(tmp_db_path)
    result = run_mpt("delete", str(pid), stdin="n\n")
    assert result.exit_code == 0
    assert "Cancelado" in result.stdout

    # row still present
    conn = sqlite3.connect(tmp_db_path)
    count = conn.execute("SELECT COUNT(*) FROM prompts WHERE id = ?", (pid,)).fetchone()[0]
    conn.close()
    assert count == 1


def test_delete_proceeds_on_y(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    pid = _seed(tmp_db_path)
    result = run_mpt("delete", str(pid), stdin="y\n")
    assert result.exit_code == 0
    assert f"#{pid} borrado" in result.stdout

    conn = sqlite3.connect(tmp_db_path)
    count = conn.execute("SELECT COUNT(*) FROM prompts").fetchone()[0]
    conn.close()
    assert count == 0


def test_delete_yes_flag_skips_confirmation(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    pid = _seed(tmp_db_path)
    result = run_mpt("delete", str(pid), "--yes")
    assert result.exit_code == 0
    assert "borrado" in result.stdout


def test_delete_missing_id_errors_without_prompt(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    _seed(tmp_db_path)
    result = run_mpt("delete", "9999", stdin="")
    assert result.exit_code == 2
    assert "no encontrado" in result.stderr.lower()


def test_delete_invalid_id_returns_1(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    result = run_mpt("delete", "abc", stdin="")
    assert result.exit_code == 1


def test_delete_json_confirmed(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    pid = _seed(tmp_db_path)
    result = run_mpt("delete", str(pid), "--yes", "--json")
    payload = json.loads(result.stdout.strip())
    assert payload == {"id": pid, "deleted": True}


def test_delete_json_cancelled(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    pid = _seed(tmp_db_path)
    result = run_mpt("delete", str(pid), "--json", stdin="n\n")
    payload = json.loads(result.stdout.strip())
    assert payload == {"id": pid, "deleted": False, "reason": "cancelled"}


def test_delete_cascades_prompt_tags(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    pid = _seed(tmp_db_path)
    run_mpt("delete", str(pid), "--yes")
    conn = sqlite3.connect(tmp_db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    leftover = conn.execute(
        "SELECT COUNT(*) FROM prompt_tags WHERE prompt_id = ?", (pid,)
    ).fetchone()[0]
    conn.close()
    assert leftover == 0
