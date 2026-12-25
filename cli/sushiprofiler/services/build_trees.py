# build_trees.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Names the build tree of each sanitizer and build type."""

from __future__ import annotations

from pathlib import Path

from sushicore.build_tree import tree_dir

from .build_type import K_CMAKE_BUILD_TYPE, BuildType
from .sanitizer import Sanitizer

#: The name of the tree of each sanitizer; ``tree_dir`` appends the build type.
K_TREE_NAME = {None: "default", Sanitizer.ADDRESS: "asan", Sanitizer.THREAD: "tsan"}


def build_dir(root: Path, sanitizer: Sanitizer | None, build_type: BuildType,
              requested: str | None = None) -> Path:
    """Returns the build tree: *requested* below *root* when given, else the one of *sanitizer*.

    The default tree is ``build/<name>-<type>``, so each build type has a tree of its own.
    """
    if requested:
        return root / requested
    return tree_dir(root, K_TREE_NAME[sanitizer], K_CMAKE_BUILD_TYPE[build_type])
