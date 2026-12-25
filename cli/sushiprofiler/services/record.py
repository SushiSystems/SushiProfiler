# record.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Runs sp_record of a tree from the current folder."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from ..config import PROFILE
from .build_trees import build_dir
from .build_type import K_CMAKE_BUILD_TYPE, BuildType, resolve_build_type
from .workspace import Workspace, current_workspace

K_APPLICATION_FOLDER = "applications"
K_RECORD_PROGRAM = "sp_record"


def record_program(folder: Path) -> Path | None:
    """Returns the sp_record program in *folder*, or None when the build has not made it."""
    for name in (f"{K_RECORD_PROGRAM}.exe", K_RECORD_PROGRAM):
        if (folder / name).is_file():
            return folder / name
    return None


def record(arguments: Sequence[str], build_type: BuildType | None = None,
           workspace: Workspace | None = None) -> int:
    """Runs sp_record of the plain tree on *arguments*, from the current folder.

    Args:
        arguments: The command, then its arguments, as sp_record takes them.
        build_type: The build whose program runs; debug when None.
        workspace: The checkout to run in; none uses the one `sp` runs in.

    Returns:
        sp_record's exit code, or 1 when the tree holds no sp_record.
    """
    space = workspace or current_workspace()
    build_type = resolve_build_type(build_type)
    tree = build_dir(space.root, None, build_type)
    folder = tree / K_APPLICATION_FOLDER / K_CMAKE_BUILD_TYPE[build_type]
    program = record_program(folder)
    if program is None:
        space.console.error(f"no {K_RECORD_PROGRAM} in {folder}; run {PROFILE.program} build first")
        return 1
    return space.runner.run([str(program), *arguments], Path.cwd(), space.build_env(tree))
