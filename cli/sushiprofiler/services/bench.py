# bench.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Runs the benchmark programs of a tree, in name order."""

from __future__ import annotations

from pathlib import Path

from ..config import PROFILE
from .build_trees import build_dir
from .build_type import K_BENCHMARK_TYPE, K_CMAKE_BUILD_TYPE, BuildType, resolve_build_type
from .workspace import Workspace, current_workspace

K_BENCHMARK_FOLDER = "benchmarks"
K_BENCHMARK_PREFIX = "sp_bench_"


def benchmark_programs(folder: Path) -> list[Path]:
    """Returns the benchmark programs in *folder*, sorted by name."""
    if not folder.is_dir():
        return []
    return sorted(path for path in folder.iterdir()
                  if path.is_file() and path.name.startswith(K_BENCHMARK_PREFIX)
                  and path.suffix in ("", ".exe"))


def bench(build_type: BuildType | None = None, workspace: Workspace | None = None) -> int:
    """Runs every built benchmark program of the plain tree in name order.

    Args:
        build_type: The build whose programs run; release when None, the type that ships.
        workspace: The checkout to run in; none uses the one `sp` runs in.

    Returns:
        The first non-zero exit code among the programs, or 1 when the tree has none.
    """
    space = workspace or current_workspace()
    root = space.root
    build_type = resolve_build_type(build_type, K_BENCHMARK_TYPE)
    tree = build_dir(root, None, build_type)
    config = K_CMAKE_BUILD_TYPE[build_type]
    programs = benchmark_programs(tree / K_BENCHMARK_FOLDER / config)
    if not programs:
        space.console.error(f"no benchmark program in {tree / K_BENCHMARK_FOLDER / config}; "
                      f"run {PROFILE.program} build --benchmarks --type release first")
        return 1
    env = space.build_env(tree)
    code = 0
    for program in programs:
        space.console.header(program.name)
        code = code or space.runner.run([str(program)], root, env)
    return code
