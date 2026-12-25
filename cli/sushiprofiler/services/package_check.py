# package_check.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Installs a tree and builds and runs its consumer against the install."""

from __future__ import annotations

from pathlib import Path

from .cmake_steps import compile_tree, compiler_arguments, configure_tree
from .workspace import Workspace

K_PACKAGE_SOURCE = Path("tests", "package")


def check_package(space: Workspace, tree: Path, env: dict[str, str], config: str) -> int:
    """Installs *tree*, then builds and runs the consumer of tests/package/ against the install."""
    root, cfg, driver = space.root, space.config, space.driver
    prefix = tree / "package-prefix"
    consumer = tree / "package"
    space.console.header("Package consumer")
    rc = space.runner.run([driver.cmake(cfg), "--install", str(tree), "--config", config,
                      "--prefix", str(prefix)], root, env)
    if rc != 0:
        return rc
    rc = configure_tree(space, consumer, config,
                        [driver.cmake(cfg), "-S", str(root / K_PACKAGE_SOURCE),
                         "-B", str(consumer), f"-DCMAKE_BUILD_TYPE={config}",
                         f"-DCMAKE_PREFIX_PATH={prefix}", *compiler_arguments(cfg)],
                        (), env, source=root / K_PACKAGE_SOURCE)
    if rc != 0:
        return rc
    rc = compile_tree(space, consumer, env, config)
    if rc != 0:
        return rc
    return driver.ctest_run(cfg, consumer, env, config=config)
