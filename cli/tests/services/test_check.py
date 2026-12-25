# test_check.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests of `sp check`: the checkers it runs."""

from __future__ import annotations

import sys
from dataclasses import replace

import pytest

from sushiprofiler.services import check as check_service
from sushiprofiler.services.workspace import Workspace

pytestmark = pytest.mark.medium

K_MODULES = (
    "sushicore.tools.documentation.check_docs_layout",
    "sushicore.tools.logs.check_logging",
)


def test_check_runs_the_package_check_command_over_the_checkout(project):
    assert check_service.check(workspace=project.workspace) == 0

    assert project.commands == [
        [sys.executable, "-m", "sushicore.tools", "check", str(project.root)]]


def _with_checkers(project, tables: dict[str, frozenset[str]]) -> Workspace:
    """Returns the workspace with two shared checkers, each listing the rules *tables* gives it."""
    return replace(project.workspace, checkers=lambda: K_MODULES,
                   list_rules=lambda module: tables.get(module, frozenset()))


def test_check_report_runs_each_shared_checker_module_with_report(project):
    space = _with_checkers(project, {})

    assert check_service.check(report=True, workspace=space) == 0

    assert project.commands == [
        [sys.executable, "-m", module, str(project.root), "--report"] for module in K_MODULES]


def test_check_with_a_rule_runs_only_the_checkers_that_list_it(project):
    space = _with_checkers(project, {"sushicore.tools.logs.check_logging": frozenset({"rule_x"})})

    assert check_service.check(rule="rule_x", workspace=space) == 0

    assert project.commands == [
        [sys.executable, "-m", "sushicore.tools.logs.check_logging", str(project.root),
         "--rule", "rule_x"]]


def test_check_with_an_unknown_rule_fails_and_says_so(project):
    space = _with_checkers(project, {})

    assert check_service.check(rule="rule_none", workspace=space) == 1

    assert project.console.texts("error") == ["no shared checker has the rule rule_none"]
