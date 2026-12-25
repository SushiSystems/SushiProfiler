# clean_target.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Holds what the shared `clean` command acts on."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from sushicore.cmake_driver import CMakeDriver

from .service_console import ServiceConsole
from .workspace import Workspace, current_workspace


@dataclass(frozen=True)
class CleanTarget:
    """What the shared `clean` command acts on: the checkout, where it prints and the driver."""

    root: Path
    console: ServiceConsole
    driver: CMakeDriver


def clean_target(workspace: Workspace | None = None) -> CleanTarget:
    """Returns the checkout *workspace* holds, or the one `sp` runs in, for the clean command."""
    space = workspace or current_workspace()
    return CleanTarget(space.root, space.console, space.driver)
