"""Cross-platform clipboard wrapper with graceful fallback."""

from __future__ import annotations

from enum import StrEnum

import pyperclip


class ClipboardStatus(StrEnum):
    OK = "ok"
    UNAVAILABLE = "unavailable"
    SKIPPED = "skipped"


def copy(text: str) -> ClipboardStatus:
    """Copy `text` to the system clipboard, returning a status code."""
    try:
        pyperclip.copy(text)
    except pyperclip.PyperclipException:
        return ClipboardStatus.UNAVAILABLE
    return ClipboardStatus.OK
