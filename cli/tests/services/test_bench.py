# test_bench.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests of `sp bench`: the programs it runs and the tree it reads."""

from __future__ import annotations

from pathlib import Path

import pytest

from sushiprofiler.services import bench as bench_service
from sushiprofiler.services.build_type import BuildType

pytestmark = pytest.mark.medium


def test_bench_runs_every_benchmark_program_in_name_order(project):
    project.configure_tree("Release")
    folder = project.tree_of("Release") / "benchmarks" / "Release"
    folder.mkdir(parents=True)
    for name in ("sp_bench_zones.exe", "sp_bench_clock.exe", "sp_zones_tests.exe"):
        (folder / name).write_text("", encoding="utf-8")

    assert bench_service.bench(workspace=project.workspace) == 0

    assert [Path(command[0]).name for command in project.commands] == [
        "sp_bench_clock.exe", "sp_bench_zones.exe"]


def test_bench_without_a_benchmark_program_fails_and_says_so(project):
    assert bench_service.bench(workspace=project.workspace) == 1

    (message,) = project.console.texts("error")
    assert "sp build --benchmarks --type release" in message and project.commands == []


def test_bench_looks_in_the_release_tree_unless_told_another(project):
    folder = project.configure_tree("Debug") / "benchmarks" / "Debug"
    folder.mkdir(parents=True)
    (folder / "sp_bench_zones.exe").write_text("", encoding="utf-8")

    assert bench_service.bench(workspace=project.workspace) == 1
    assert bench_service.bench(BuildType.DEBUG, workspace=project.workspace) == 0
