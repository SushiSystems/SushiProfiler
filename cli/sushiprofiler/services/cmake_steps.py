# cmake_steps.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Writes the cmake arguments of this machine, and configures and compiles a tree."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from sushicore import build_admission
from sushicore.job_resolution import resolve_jobs
from sushicore.toolchain_args import c_compiler_for
from sushicore.tree_guard import refuse_unfit_tree

from ..config import Config
from .workspace import Workspace


def compiler_arguments(cfg: Config) -> list[str]:
    """Returns the generator and compiler arguments of a configure."""
    arguments: list[str] = []
    generator = cfg.resolved_generator()
    if generator:
        arguments += ["-G", generator]
    if generator == "Ninja":
        arguments += [f"-DCMAKE_MAKE_PROGRAM={cfg.resolved_ninja()}"]
    compiler = cfg.resolved_compiler()
    if compiler:
        arguments += [f"-DCMAKE_CXX_COMPILER={compiler}",
                      f"-DCMAKE_C_COMPILER={c_compiler_for(compiler)}"]
    return arguments


def _gate_arguments(cfg: Config, tree: Path) -> list[str]:
    """Returns the `-D` arguments that run every compile and link of *tree* through the gate."""
    cache = build_admission.compiler_cache(cfg.ccache_exe)
    return [f"-D{entry}" for entry in build_admission.launcher_defines(tree, cache)]


def configure_tree(space: Workspace, tree: Path, cmake_type: str, command: list[str],
                   defines: Sequence[str], env: dict[str, str], source: Path | None = None) -> int:
    """Configures *tree* with *command* and the gate, once the tree is known to be its own.

    Args:
        source: The folder *command* configures from; the checkout root when None.

    Raises:
        sushicore.errors.ConfigError: *tree* is configured as another build type than *cmake_type*,
            with another generator, or for another source folder.
        sushicore.build_admission.BuildStoppedError: the owner stopped builds of *tree*.
    """
    refuse_unfit_tree(space.driver, tree, build_type=cmake_type,
                      generator=space.config.resolved_generator(), source=source or space.root,
                      program="sp", defines=defines)
    return space.driver.configure([*command, *_gate_arguments(space.config, tree)],
                                  cwd=space.root, env=env)


def compile_tree(space: Workspace, tree: Path, env: dict[str, str], config: str,
                 keep_going: bool = False) -> int:
    """Compiles *tree* with the jobs of the build_jobs key, else one per hardware thread.

    The gate holds each edge back until it fits.

    Args:
        keep_going: Goes on after an error with every step that does not need the failed one.
    """
    return space.driver.compile(space.config, tree, cwd=space.root, env=env, config=config,
                                jobs=resolve_jobs(None, space.config.build_jobs,
                                                  build_admission.hardware_threads),
                                keep_going=keep_going)
