# tree_switches.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Holds the cache variables that switch the tests, the applications and the benchmarks."""

from __future__ import annotations

K_BENCHMARKS_VARIABLE = "SP_BUILD_BENCHMARKS"
K_TESTS_VARIABLE = "SP_BUILD_TESTS"
K_APPLICATIONS_VARIABLE = "SP_BUILD_APPLICATIONS"


def tree_switches(lean: bool) -> dict[str, str]:
    """Returns the cache variables of the tree's contents and their values for *lean* or not.

    The tests and the applications are on unless *lean*. A lean build also turns the
    benchmarks off; a plain build leaves them to ``--benchmarks``.
    """
    state = "OFF" if lean else "ON"
    switches = {K_TESTS_VARIABLE: state, K_APPLICATIONS_VARIABLE: state}
    if lean:
        switches[K_BENCHMARKS_VARIABLE] = "OFF"
    return switches


def benchmarks_defines(benchmarks: bool | None) -> list[str]:
    """Returns the cache variable that switches the benchmark programs on or off, as `VAR=VALUE`.

    Args:
        benchmarks: True builds them, False stops building them, None leaves the cached value.
    """
    if benchmarks is None:
        return []
    return [f"{K_BENCHMARKS_VARIABLE}={'ON' if benchmarks else 'OFF'}"]
