from __future__ import annotations

from dataclasses import FrozenInstanceError
from datetime import UTC, datetime

import pytest

from mpt.errors import DataError, UsageError
from mpt.models import (
    Prompt,
    normalize_tags,
    parse_tags_arg,
    validate_content,
    validate_title,
)


def test_validate_title_rejects_empty() -> None:
    with pytest.raises(DataError):
        validate_title("")


def test_validate_title_rejects_whitespace_only() -> None:
    with pytest.raises(DataError):
        validate_title("   \t")


def test_validate_title_rejects_multiline() -> None:
    with pytest.raises(DataError):
        validate_title("línea 1\nlínea 2")


def test_validate_title_strips_whitespace() -> None:
    assert validate_title("  hola  ") == "hola"


def test_validate_content_rejects_empty() -> None:
    with pytest.raises(DataError):
        validate_content("")


def test_validate_content_accepts_multiline() -> None:
    body = "línea 1\nlínea 2"
    assert validate_content(body) == body


def test_normalize_tags_lowercases_and_dedupes() -> None:
    assert normalize_tags(["Email", "email", "WORK"]) == ("email", "work")


def test_normalize_tags_ignores_empty_strings() -> None:
    assert normalize_tags(["", " ", "x"]) == ("x",)


def test_normalize_tags_rejects_invalid_characters() -> None:
    with pytest.raises(UsageError):
        normalize_tags(["hola mundo"])


def test_normalize_tags_allows_dashes_and_underscores() -> None:
    assert normalize_tags(["snake_case", "kebab-case"]) == ("snake_case", "kebab-case")


def test_parse_tags_arg_none_returns_empty() -> None:
    assert parse_tags_arg(None) == ()


def test_parse_tags_arg_splits_on_comma() -> None:
    assert parse_tags_arg("a,b,c") == ("a", "b", "c")


def test_prompt_is_frozen() -> None:
    p = Prompt(id=1, title="t", content="c", tags=(), created_at=datetime.now(UTC))
    with pytest.raises(FrozenInstanceError):
        p.title = "otro"  # type: ignore[misc]
