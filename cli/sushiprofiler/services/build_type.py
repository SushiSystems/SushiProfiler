# build_type.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Names the build types a command takes and the CMake type of each."""

from __future__ import annotations

import enum

from sushicore.build_tree import K_DEFAULT_BUILD_TYPE


class BuildType(str, enum.Enum):
    """Names the build types `--type` accepts."""

    DEBUG = "debug"
    RELEASE = "release"
    RELWITHDEBINFO = "relwithdebinfo"


K_CMAKE_BUILD_TYPE = {
    BuildType.DEBUG: "Debug",
    BuildType.RELEASE: "Release",
    BuildType.RELWITHDEBINFO: "RelWithDebInfo",
}

#: The type a command builds when it is not told one, and the type a benchmark runs in.
K_DEFAULT_TYPE = BuildType(K_DEFAULT_BUILD_TYPE.lower())
K_BENCHMARK_TYPE = BuildType.RELEASE


def resolve_build_type(requested: BuildType | None,
                       default: BuildType = K_DEFAULT_TYPE) -> BuildType:
    """Returns *requested*, else *default*; the type picks the tree, so no tree is asked."""
    return default if requested is None else requested
