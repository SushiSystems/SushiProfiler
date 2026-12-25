# workspace.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Holds the checkout a service acts on and what it reaches the outside through."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

from sushicore.cmake_driver import CMakeDriver
from sushicore.proc import CommandRunner, Runner

from .. import console
from ..config import PROFILE, Config, find_project_root, load_config
from ..env import load_build_env
from .checkers import package_checkers, rules_of
from .service_console import ServiceConsole


@dataclass(frozen=True)
class Workspace:
    """Holds what a service acts on and acts through.

    Attributes:
        root: The checkout's root folder.
        config: The resolved configuration.
        console: Where the service prints.
        runner: What starts cmake, ctest, the checkers and the programs.
        environment: The environment the started commands run under; ``None`` assembles it per
            tree through ``sushiprofiler.env.load_build_env``.
        checkers: Returns the modules of the shared checkers `sp check --report` and `--rule` run
            one by one; none reads the list ``sushicore.tools.check_all`` runs.
        list_rules: Returns the rules a checker module lists; none starts it with --list-rules.
    """

    root: Path
    config: Config
    console: ServiceConsole
    runner: CommandRunner
    environment: Mapping[str, str] | None = None
    checkers: Callable[[], Sequence[str]] | None = None
    list_rules: Callable[[str], frozenset[str]] | None = None

    @cached_property
    def driver(self) -> CMakeDriver:
        """Returns the cmake and ctest driver over this workspace's console and runner."""
        return CMakeDriver(self.console, self.runner)

    def shared_checkers(self) -> Sequence[str]:
        """Returns the module of each shared checker, in the order SushiCore's check runs them."""
        return (self.checkers or package_checkers)()

    def rules_of(self, module: str) -> frozenset[str]:
        """Returns the rule names the checker *module* lists."""
        return (self.list_rules or rules_of)(module)

    def build_env(self, tree: Path) -> dict[str, str]:
        """Returns the environment cmake, ctest and the programs run under for *tree*."""
        if self.environment is not None:
            return dict(self.environment)
        return load_build_env(self.config, tree)


def current_workspace() -> Workspace:
    """Returns the workspace of the checkout `sp` runs in, with the real console and runner."""
    return Workspace(find_project_root(), load_config(), console,
                     Runner(console, PROFILE.program))
