# test_record.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests of `sp record`: the program it finds and what it hands it."""

from __future__ import annotations

from pathlib import Path

import pytest

from sushiprofiler.services import record as record_service
from sushiprofiler.services.build_type import BuildType

pytestmark = pytest.mark.medium


def test_record_runs_sp_record_of_the_asked_type_with_the_arguments(project):
    folder = project.configure_tree("Release") / "applications" / "Release"
    folder.mkdir(parents=True)
    (folder / "sp_record.exe").write_text("", encoding="utf-8")

    assert record_service.record(["validate", "run.json"], BuildType.RELEASE,
                                 workspace=project.workspace) == 0

    (command,) = project.commands
    assert Path(command[0]).name == "sp_record.exe" and command[1:] == ["validate", "run.json"]


def test_record_defaults_to_the_debug_tree(project):
    folder = project.configure_tree("Debug") / "applications" / "Debug"
    folder.mkdir(parents=True)
    (folder / "sp_record.exe").write_text("", encoding="utf-8")

    assert record_service.record(["validate", "run.json"], workspace=project.workspace) == 0


def test_record_without_the_program_fails_and_says_so(project):
    assert record_service.record(["validate", "run.json"], workspace=project.workspace) == 1

    (message,) = project.console.texts("error")
    assert "sp build" in message and project.commands == []
