"""Typed exception hierarchy and exit code mapping for `mpt`."""

from __future__ import annotations


class MptError(Exception):
    exit_code: int = 1


class UsageError(MptError):
    exit_code = 1


class DataError(MptError):
    exit_code = 2


class EnvError(MptError):
    exit_code = 3


def exit_code_for(exc: BaseException) -> int:
    if isinstance(exc, MptError):
        return exc.exit_code
    return 1
