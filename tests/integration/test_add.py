from __future__ import annotations

import json
import sqlite3
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


def test_add_with_flags_creates_prompt(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    result = run_mpt(
        "add",
        "--title",
        "saludo formal",
        "--content",
        "Eres un asistente profesional",
        "--tags",
        "email,formal",
    )
    assert result.exit_code == 0, result.stderr
    assert "guardado" in result.stdout

    conn = sqlite3.connect(tmp_db_path)
    rows = conn.execute("SELECT title, content FROM prompts").fetchall()
    conn.close()
    assert rows == [("saludo formal", "Eres un asistente profesional")]


def test_add_interactive_mode_when_no_flags(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    # Title prompt → "interactivo", content prompt → multi-line ending with EOF,
    # tags prompt → "email"
    stdin = "interactivo\nun prompt\nde dos líneas\n"
    # After both readline / read, the test fixture's StringIO will be exhausted.
    result = run_mpt("add", stdin=stdin)
    # interactive mode reads title via readline (1 line), content via read() (rest)
    # then tags via readline — but stream is empty by then, so tags = ()
    assert result.exit_code == 0, result.stderr


def test_add_rejects_empty_title(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    result = run_mpt("add", "--title", "   ", "--content", "x")
    assert result.exit_code == 2
    assert "título" in result.stderr.lower()


def test_add_rejects_empty_content(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    result = run_mpt("add", "--title", "x", "--content", "")
    assert result.exit_code == 2
    assert "contenido" in result.stderr.lower()


def test_add_json_outputs_single_line(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    result = run_mpt(
        "add",
        "--title",
        "t",
        "--content",
        "c",
        "--json",
    )
    assert result.exit_code == 0
    line = result.stdout.strip()
    assert "\n" not in line
    payload = json.loads(line)
    assert payload["id"] == 1
    assert payload["created_at"].endswith("Z")


def test_add_first_run_creates_db_file(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    assert not tmp_db_path.exists()
    result = run_mpt("add", "--title", "t", "--content", "c")
    assert result.exit_code == 0
    assert tmp_db_path.exists()


def test_add_rejects_invalid_tag(run_mpt, tmp_db_path: Path) -> None:  # type: ignore[no-untyped-def]
    result = run_mpt(
        "add",
        "--title",
        "t",
        "--content",
        "c",
        "--tags",
        "with space",
    )
    assert result.exit_code == 1
    assert "tag" in result.stderr.lower()
