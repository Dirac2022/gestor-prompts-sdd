from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from mpt import db

if TYPE_CHECKING:
    from pathlib import Path


def _seed(tmp_db_path: Path) -> None:
    conn = db.connect(tmp_db_path)
    db.init_schema(conn)
    now = datetime(2026, 5, 22, 18, 0, 0, tzinfo=UTC)
    db.insert_prompt(conn, "Resumen ejecutivo", "Hacer un Resumen breve", (), now)
    db.insert_prompt(conn, "saludo", "Eres un asistente formal", (), now)
    db.insert_prompt(conn, "otro", "ningún match aquí", (), now)
    conn.close()


def test_search_finds_by_title_case_insensitive(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    _seed(tmp_db_path)
    result = run_mpt("search", "resumen")
    assert result.exit_code == 0
    assert "Resumen ejecutivo" in result.stdout


def test_search_finds_in_content(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    _seed(tmp_db_path)
    result = run_mpt("search", "asistente")
    assert result.exit_code == 0
    assert "saludo" in result.stdout


def test_search_no_results(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    _seed(tmp_db_path)
    result = run_mpt("search", "xyz123zzz")
    assert result.exit_code == 0
    assert "Sin resultados" in result.stdout


def test_search_json(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    _seed(tmp_db_path)
    result = run_mpt("search", "resumen", "--json")
    assert result.exit_code == 0
    payload = json.loads(result.stdout.strip())
    assert len(payload["results"]) == 1
    item = payload["results"][0]
    assert "id" in item and "title" in item and "snippet" in item
    assert "resumen" in item["snippet"].lower()


def test_search_json_empty(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    _seed(tmp_db_path)
    result = run_mpt("search", "xyz123zzz", "--json")
    assert result.exit_code == 0
    payload = json.loads(result.stdout.strip())
    assert payload == {"results": []}
