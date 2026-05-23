from __future__ import annotations

from mpt.errors import DataError, EnvError, MptError, UsageError, exit_code_for


def test_usage_error_maps_to_1() -> None:
    assert exit_code_for(UsageError("x")) == 1


def test_data_error_maps_to_2() -> None:
    assert exit_code_for(DataError("x")) == 2


def test_env_error_maps_to_3() -> None:
    assert exit_code_for(EnvError("x")) == 3


def test_base_mpt_error_default_exit_code() -> None:
    err = MptError("x")
    assert exit_code_for(err) == 1


def test_unknown_exception_falls_back_to_1() -> None:
    assert exit_code_for(RuntimeError("x")) == 1
