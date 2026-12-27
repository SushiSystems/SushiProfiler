# build.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Configures and builds a tree of SushiProfiler."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from sushicore import build_admission, build_report, cmake_cache
from sushicore.ninja_log import NinjaLogMark, mark_ninja_log

from .build_trees import build_dir
from .build_type import K_CMAKE_BUILD_TYPE, BuildType, resolve_build_type
from .cmake_steps import compile_tree, compiler_arguments, configure_tree
from .sanitizer import Sanitizer
from .tree_switches import benchmarks_defines, tree_switches
from .workspace import Workspace, current_workspace


def _needs_configure(space: Workspace, tree: Path, build_type: BuildType,
                     sanitizer: Sanitizer | None, switches: dict[str, str]) -> bool:
    """Returns whether *tree* must be configured before it is compiled."""
    cfg = space.config
    if not (tree / "CMakeCache.txt").is_file():
        return True
    expect = {"SP_SANITIZE": sanitizer.value if sanitizer else "", **switches}
    if not cfg.is_multi_config():
        expect["CMAKE_BUILD_TYPE"] = K_CMAKE_BUILD_TYPE[build_type]
    generator = cfg.resolved_generator()
    if generator:
        return space.driver.needs_configure(tree, generator, expect=expect)
    return any(cmake_cache.cached_value(tree, key) != value for key, value in expect.items())


def build(build_type: BuildType | None = None,
          defines: Sequence[str] = (), sanitizer: Sanitizer | None = None,
          benchmarks: bool | None = None, lean: bool = False,
          tree_path: str | None = None, keep_going: bool = False, report: bool = False,
          workspace: Workspace | None = None) -> int:
    """Configures the tree of *sanitizer* and *build_type* when it needs it or *defines* are
    given, then compiles it.

    Args:
        defines: `VAR=VALUE` cache variables; any of them reconfigures a configured tree.
        build_type: The type to build; debug when None. Each type has its own tree.
        sanitizer: Builds in that sanitizer's own tree, build/asan-<type>/ or build/tsan-<type>/.
        benchmarks: True builds the benchmark programs, False stops building them, None keeps
            what the tree has.
        lean: Builds no tests, applications or benchmarks; what a library package is built as.
        tree_path: The tree to build in, below the project root, in place of the default one.
        keep_going: Goes on after an error with every step that does not need the failed one.
        report: Measures the build, then prints its report and writes it into the tree.
        workspace: The checkout to build; none builds the one `sp` runs in.

    Returns:
        The exit code; 2 when *lean* and ``benchmarks=True`` ask for opposite things.
    """
    space = workspace or current_workspace()
    if lean and benchmarks:
        space.console.error("--lean builds no benchmark programs, so --benchmarks cannot join it")
        return 2
    defines = [*defines, *benchmarks_defines(benchmarks)]
    switches = tree_switches(lean)
    root, cfg = space.root, space.config
    build_type = resolve_build_type(build_type)
    tree = build_dir(root, sanitizer, build_type, tree_path)
    env = space.build_env(tree)

    if defines or _needs_configure(space, tree, build_type, sanitizer, switches):
        command = [space.driver.cmake(cfg), "-S", str(root), "-B", str(tree),
                   f"-DCMAKE_BUILD_TYPE={K_CMAKE_BUILD_TYPE[build_type]}",
                   f"-DSP_SANITIZE={sanitizer.value if sanitizer else ''}",
                   *(f"-D{name}={value}" for name, value in switches.items()),
                   *compiler_arguments(cfg)]
        for define in defines:
            command += ["-D", define]
        rc = configure_tree(space, tree, K_CMAKE_BUILD_TYPE[build_type], command, defines, env)
        if rc != 0:
            return rc

    mark = mark_ninja_log(tree)
    rc = compile_tree(space, tree, env, K_CMAKE_BUILD_TYPE[build_type], keep_going)
    if report:
        _print_report(space, tree, mark)
    return rc


def _print_report(space: Workspace, tree: Path, mark: NinjaLogMark) -> None:
    """Prints the report of the build that ran in *tree* after *mark*, and writes it into *tree*."""
    measured = build_report.of_build(tree, mark, build_admission.state_dir(tree))
    for line in measured.lines():
        space.console.info(line)
    space.console.info(f"Report: {measured.write(tree)}")
