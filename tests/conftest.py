"""Shared fixtures: temp DB path, fake clipboard, in-process CLI runner."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from io import StringIO
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


@pytest.fixture
def tmp_db_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    db_file = tmp_path / "prompts.db"
    monkeypatch.setenv("MPT_DB_PATH", str(db_file))
    return db_file


@pytest.fixture
def frozen_now() -> datetime:
    return datetime(2026, 5, 22, 18, 48, 31, tzinfo=UTC)


@dataclass
class FakeClipboard:
    last: str | None = None
    available: bool = True
    calls: int = 0


@pytest.fixture
def fake_clipboard(monkeypatch: pytest.MonkeyPatch) -> FakeClipboard:
    from mpt import clipboard

    state = FakeClipboard()

    def fake_copy(text: str) -> clipboard.ClipboardStatus:
        state.calls += 1
        if not state.available:
            return clipboard.ClipboardStatus.UNAVAILABLE
        state.last = text
        return clipboard.ClipboardStatus.OK

    monkeypatch.setattr(clipboard, "copy", fake_copy)
    return state


@dataclass
class CliResult:
    exit_code: int
    stdout: str
    stderr: str


@pytest.fixture
def run_mpt(
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[object]:
    """Yield a callable that invokes `mpt.cli.main(argv)` and returns CliResult."""

    from mpt.cli import main

    def runner(*argv: str, stdin: str = "") -> CliResult:
        monkeypatch.setattr("sys.stdin", StringIO(stdin))
        capsys.readouterr()  # discard prior output
        exit_code = main(list(argv))
        captured = capsys.readouterr()
        return CliResult(exit_code=exit_code, stdout=captured.out, stderr=captured.err)

    yield runner
