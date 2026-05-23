"""Domain model: `Prompt` plus validation/normalization helpers."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from mpt.errors import DataError, UsageError

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import datetime

_TAG_RE = re.compile(r"^[a-z0-9_-]+$")


@dataclass(frozen=True, slots=True)
class Prompt:
    id: int
    title: str
    content: str
    tags: tuple[str, ...]
    created_at: datetime


def validate_title(raw: str) -> str:
    stripped = raw.strip()
    if not stripped:
        raise DataError("título vacío; proporciona un título no vacío")
    if "\n" in stripped or "\r" in stripped:
        raise DataError("el título debe ser una sola línea")
    return stripped


def validate_content(raw: str) -> str:
    if not raw.strip():
        raise DataError("contenido vacío; proporciona contenido no vacío")
    return raw


def normalize_tags(raw_tags: Iterable[str]) -> tuple[str, ...]:
    seen: list[str] = []
    for raw in raw_tags:
        candidate = raw.strip().lower()
        if not candidate:
            continue
        if not _TAG_RE.match(candidate):
            raise UsageError(f"tag inválido: {candidate!r}; usa solo [a-z0-9_-]")
        if candidate not in seen:
            seen.append(candidate)
    return tuple(seen)


def parse_tags_arg(raw: str | None) -> tuple[str, ...]:
    """Parse a comma-separated --tags string into a normalized tuple."""
    if raw is None:
        return ()
    return normalize_tags(raw.split(","))
