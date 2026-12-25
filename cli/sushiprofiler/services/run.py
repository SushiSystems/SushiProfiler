# run.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Runs a program a tree already holds."""

from __future__ import annotations

from collections.abc import Sequence

from sushicore.discovery import ExecutableIndex
from sushicore.run_program import run_program

from ..config import PROFILE
from .build_trees import build_dir
from .build_type import BuildType, resolve_build_type
from .sanitizer import Sanitizer
from .workspace import Workspace, current_workspace

_INDEX = ExecutableIndex(skip_dirs=PROFILE.sibling_skip_dirs())


def run(target: str | None = None, pick: bool = False, list_all: bool = False,
        app_args: Sequence[str] = (), build_type: BuildType | None = None,
        sanitizer: Sanitizer | None = None, workspace: Workspace | None = None) -> int:
    """Runs a program the tree of *build_type* and *sanitizer* already holds; builds nothing.

    Args:
        target: The program's name, matched exactly, then as a substring; with none, the pick runs.
        pick: Prompts for one built example from a list and ignores *target*.
        list_all: Makes the prompt list every program, not only the examples.
        app_args: Arguments handed to the program unchanged.
        build_type: Whose tree to look in; debug when None.
        workspace: The checkout to run from; none uses the one `sp` runs in.

    Returns:
        1 when there is no build tree or no match, else the program's exit code.
    """
    space = workspace or current_workspace()
    tree = build_dir(space.root, sanitizer, resolve_build_type(build_type))
    if not tree.is_dir():
        space.console.error(f"{tree} does not exist. Run `{PROFILE.program} build` first.")
        return 1
    space.console.header("Project Run")
    return run_program(
        _INDEX, space.console, space.runner, build_dir=tree, project_root=space.root,
        env=space.build_env(tree), target=target, pick=pick or target is None,
        list_all=list_all, app_args=app_args)
