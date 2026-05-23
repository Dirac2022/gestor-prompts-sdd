from __future__ import annotations

import json
from datetime import UTC, datetime

from mpt.models import Prompt
from mpt.output import (
    format_iso,
    format_table,
    json_line,
    make_snippet,
    render_list_human,
    render_search_human,
)


def test_json_line_is_single_line() -> None:
    out = json_line({"id": 7, "title": "hola"})
    assert "\n" not in out
    assert json.loads(out) == {"id": 7, "title": "hola"}


def test_format_iso_uses_z_suffix() -> None:
    dt = datetime(2026, 5, 22, 18, 48, 31, tzinfo=UTC)
    assert format_iso(dt) == "2026-05-22T18:48:31Z"


def test_format_table_aligns_columns() -> None:
    out = format_table([("1", "hola", "x"), ("100", "mundo", "y")], ["ID", "T", "C"])
    lines = out.splitlines()
    assert lines[0].startswith("ID ")
    # column starts must align
    assert lines[1].index("hola") == lines[2].index("mundo")


def test_make_snippet_returns_context_around_needle() -> None:
    text = "lorem ipsum dolor sit amet, vamos a buscar la palabra resumen dentro de este texto."
    snippet = make_snippet(text, "resumen", window=10)
    assert "resumen" in snippet
    assert snippet.startswith("…")


def test_make_snippet_no_ellipsis_when_at_start() -> None:
    snippet = make_snippet("resumen breve", "resumen", window=10)
    assert not snippet.startswith("…")


def test_make_snippet_falls_back_when_needle_absent() -> None:
    snippet = make_snippet("texto cualquiera", "ausente", window=5)
    # falls back to a head — must not raise, must be a string
    assert isinstance(snippet, str)


def test_render_list_human_includes_header() -> None:
    p = Prompt(
        id=1,
        title="hola",
        content="...",
        tags=("email",),
        created_at=datetime(2026, 5, 22, 18, 48, tzinfo=UTC),
    )
    out = render_list_human([p])
    assert "ID" in out and "TITLE" in out
    assert "hola" in out
    assert "email" in out


def test_render_search_human_includes_snippet() -> None:
    p = Prompt(
        id=2,
        title="hola",
        content="lorem resumen ipsum",
        tags=(),
        created_at=datetime(2026, 5, 22, tzinfo=UTC),
    )
    out = render_search_human([(p, "...resumen...")])
    assert "MATCH" in out
    assert "resumen" in out
