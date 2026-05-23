"""Human-readable and JSON output helpers."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from mpt.models import Prompt

_LOCAL_FMT = "%Y-%m-%d %H:%M"
_ISO_FMT = "%Y-%m-%dT%H:%M:%SZ"


def format_local(dt: datetime) -> str:
    return dt.astimezone().strftime(_LOCAL_FMT)


def format_iso(dt: datetime) -> str:
    return dt.astimezone(UTC).strftime(_ISO_FMT)


def json_line(payload: dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"), sort_keys=False)


def format_table(rows: Sequence[Sequence[str]], headers: Sequence[str]) -> str:
    if not rows:
        return ""
    columns = list(zip(headers, *rows, strict=False))
    widths = [max(len(str(cell)) for cell in column) for column in columns]
    lines: list[str] = []
    header_line = "  ".join(h.ljust(w) for h, w in zip(headers, widths, strict=True))
    lines.append(header_line.rstrip())
    for row in rows:
        line = "  ".join(str(cell).ljust(w) for cell, w in zip(row, widths, strict=True))
        lines.append(line.rstrip())
    return "\n".join(lines)


def make_snippet(content: str, needle: str, window: int = 40) -> str:
    """Return a short context snippet around the first case-insensitive match.

    Falls back to the first `window*2` characters when `needle` is not
    found (defensive — search SQL is the source of truth and should
    have filtered already).
    """
    haystack = content
    idx = haystack.lower().find(needle.lower())
    if idx == -1:
        head = haystack[: window * 2]
        return head + ("…" if len(haystack) > window * 2 else "")
    start = max(0, idx - window)
    end = min(len(haystack), idx + len(needle) + window)
    prefix = "…" if start > 0 else ""
    suffix = "…" if end < len(haystack) else ""
    snippet = haystack[start:end].replace("\n", " ")
    return f"{prefix}{snippet}{suffix}"


def render_list_human(prompts: Iterable[Prompt]) -> str:
    rows = [(str(p.id), p.title, ",".join(p.tags), format_local(p.created_at)) for p in prompts]
    return format_table(rows, ["ID", "TITLE", "TAGS", "CREATED"])


def render_search_human(results: Iterable[tuple[Prompt, str]]) -> str:
    rows = [(str(p.id), p.title, snippet) for p, snippet in results]
    return format_table(rows, ["ID", "TITLE", "MATCH"])
