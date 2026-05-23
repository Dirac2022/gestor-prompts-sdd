from __future__ import annotations

from pathlib import Path

from mpt.config import resolve_db_path


def test_mpt_db_path_takes_precedence() -> None:
    env = {"MPT_DB_PATH": "/custom/path/db.sqlite", "XDG_CONFIG_HOME": "/ignored"}
    assert resolve_db_path(env) == Path("/custom/path/db.sqlite")


def test_xdg_config_home_used_when_no_override() -> None:
    env = {"XDG_CONFIG_HOME": "/home/test/.config-alt"}
    assert resolve_db_path(env) == Path("/home/test/.config-alt/mpt/prompts.db")


def test_default_falls_back_to_home_config(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    monkeypatch.setenv("HOME", "/home/test-default")
    env: dict[str, str] = {}
    assert resolve_db_path(env) == Path("/home/test-default/.config/mpt/prompts.db")


def test_mpt_db_path_expands_user(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    monkeypatch.setenv("HOME", "/home/whoever")
    env = {"MPT_DB_PATH": "~/custom/db.sqlite"}
    assert resolve_db_path(env) == Path("/home/whoever/custom/db.sqlite")
