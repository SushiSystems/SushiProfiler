# env.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Assembles the environment cmake and ctest run under for the compiler `sp` found.

What a found clang++ needs on Windows and how the snapshot is cached are in cli/README.md, "env.py".
"""

from __future__ import annotations

from pathlib import Path

from sushicore.compiler_build_env import CompilerBuildEnv

from . import console
from .config import Config
from .host import Host
from .host_system import SystemHost

_BUILD_ENV = CompilerBuildEnv(console=console, cache_name=".sushiprofiler_env.json")


def load_build_env(cfg: Config, build_dir: Path, host: Host | None = None) -> dict[str, str]:
    """Returns the environment of the cmake and ctest subprocesses for the compiler of *cfg*.

    Args:
        cfg: The resolved configuration.
        build_dir: Where the Visual Studio snapshot is cached.
        host: Where the environment and the compiler search come from; the system when None.
    """
    host = host or SystemHost()
    return _BUILD_ENV.load(cfg, cfg.resolved_compiler(host), build_dir, host.environment())
