from __future__ import annotations

from typing import TYPE_CHECKING

import pyperclip

from mpt import clipboard

if TYPE_CHECKING:
    import pytest


def test_copy_returns_ok_on_success(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict[str, str] = {}

    def fake_copy(text: str) -> None:
        captured["text"] = text

    monkeypatch.setattr(pyperclip, "copy", fake_copy)
    assert clipboard.copy("hola") is clipboard.ClipboardStatus.OK
    assert captured["text"] == "hola"


def test_copy_returns_unavailable_on_exception(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_copy(_text: str) -> None:
        raise pyperclip.PyperclipException("no display")

    monkeypatch.setattr(pyperclip, "copy", fake_copy)
    assert clipboard.copy("hola") is clipboard.ClipboardStatus.UNAVAILABLE
