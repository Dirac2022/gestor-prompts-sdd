from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from mpt import db

if TYPE_CHECKING:
    from pathlib import Path


def _seed(tmp_db_path: Path, content: str = "Eres un asistente.") -> int:
    conn = db.connect(tmp_db_path)
    db.init_schema(conn)
    pid = db.insert_prompt(
        conn,
        "saludo",
        content,
        ("email",),
        datetime(2026, 5, 22, 18, 48, 31, tzinfo=UTC),
    )
    conn.close()
    return pid


def test_get_prints_content_and_copies_to_clipboard(
    run_mpt, tmp_db_path: Path, fake_clipboard
) -> None:  # type: ignore[no-untyped-def]
    pid = _seed(tmp_db_path)
    result = run_mpt("get", str(pid))
    assert result.exit_code == 0
    assert result.stdout.startswith("Eres un asistente.")
    assert fake_clipboard.last == "Eres un asistente."


def test_get_warns_when_clipboard_unavailable(run_mpt, tmp_db_path: Path, fake_clipboard) -> None:  # type: ignore[no-untyped-def]
    pid = _seed(tmp_db_path)
    fake_clipboard.available = False
    result = run_mpt("get", str(pid))
    assert result.exit_code == 0
    assert "Eres un asistente." in result.stdout
    assert "portapapeles" in result.stderr.lower()


def test_get_no_copy_flag_skips_clipboard(run_mpt, tmp_db_path: Path, fake_clipboard) -> None:  # type: ignore[no-untyped-def]
    pid = _seed(tmp_db_path)
    result = run_mpt("get", str(pid), "--no-copy", "--json")
    assert result.exit_code == 0
    payload = json.loads(result.stdout.strip())
    assert payload["clipboard"] == "skipped"
    assert fake_clipboard.calls == 0


def test_get_missing_id_returns_2(run_mpt, tmp_db_path: Path, fake_clipboard) -> None:  # type: ignore[no-untyped-def]
    _seed(tmp_db_path)
    result = run_mpt("get", "9999")
    assert result.exit_code == 2
    assert "no encontrado" in result.stderr.lower()


def test_get_non_numeric_id_returns_1(run_mpt, tmp_db_path: Path, fake_clipboard) -> None:  # type: ignore[no-untyped-def]
    _seed(tmp_db_path)
    result = run_mpt("get", "abc")
    assert result.exit_code == 1
    assert "id" in result.stderr.lower()


def test_get_json_full_payload(run_mpt, tmp_db_path: Path, fake_clipboard) -> None:  # type: ignore[no-untyped-def]
    pid = _seed(tmp_db_path)
    result = run_mpt("get", str(pid), "--json")
    assert result.exit_code == 0
    payload = json.loads(result.stdout.strip())
    assert payload["id"] == pid
    assert payload["title"] == "saludo"
    assert payload["content"] == "Eres un asistente."
    assert payload["tags"] == ["email"]
    assert payload["clipboard"] == "ok"
    assert payload["created_at"].endswith("Z")
