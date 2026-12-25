# test_build.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests of `sp build`: the tree it takes, what it hands cmake and what it refuses."""

from __future__ import annotations

from pathlib import Path

import pytest
from command_lines import is_compile, is_configure, value_after
from sushicore import build_admission
from sushicore.errors import ConfigError

from sushiprofiler.services import build as build_service
from sushiprofiler.services.build_type import BuildType
from sushiprofiler.services.sanitizer import Sanitizer

pytestmark = pytest.mark.medium


def test_a_build_without_a_type_configures_the_debug_tree(project):
    assert build_service.build(workspace=project.workspace) == 0

    configure, compile_ = project.commands
    assert "-DCMAKE_BUILD_TYPE=Debug" in configure
    assert Path(value_after(configure, "-B")) == project.tree_of("Debug")
    assert Path(value_after(compile_, "--build")) == project.tree_of("Debug")


@pytest.mark.parametrize("build_type, folder", [
    (BuildType.DEBUG, "default-debug"),
    (BuildType.RELEASE, "default-release"),
    (BuildType.RELWITHDEBINFO, "default-relwithdebinfo"),
])
def test_each_build_type_has_a_tree_of_its_own(project, build_type, folder):
    assert build_service.build(build_type, workspace=project.workspace) == 0

    assert Path(value_after(project.commands[0], "-B")) == project.root / "build" / folder


def test_a_configure_of_another_type_into_a_tree_is_refused(project):
    project.configure_tree("Debug")

    with pytest.raises(ConfigError, match="Debug tree"):
        build_service.build(BuildType.RELEASE, defines=["A=1"], tree_path="build/default-debug",
                            workspace=project.workspace)

    assert project.commands == []


def test_a_tree_of_another_generator_is_refused_and_kept(project):
    tree = project.configure_tree("Debug")
    cache = tree / "CMakeCache.txt"
    cache.write_text(cache.read_text(encoding="utf-8").replace("=Ninja", "=Another Generator"),
                     encoding="utf-8")
    (tree / "object.o").write_text("", encoding="utf-8")

    with pytest.raises(ConfigError, match="`sp clean`"):
        build_service.build(BuildType.DEBUG, defines=["A=1"], workspace=project.workspace)

    assert project.commands == []
    assert (tree / "object.o").is_file()


def test_a_define_of_the_build_type_is_refused(project):
    with pytest.raises(ConfigError, match="CMAKE_BUILD_TYPE"):
        build_service.build(defines=["CMAKE_BUILD_TYPE=Release"], workspace=project.workspace)

    assert project.commands == []


def test_a_stopped_gate_refuses_the_configure(project):
    stop = build_admission.stop_file(project.tree_of("Debug"))
    stop.parent.mkdir(parents=True)
    stop.write_text("", encoding="utf-8")

    with pytest.raises(build_admission.BuildStoppedError):
        build_service.build(workspace=project.workspace)

    assert project.commands == []


def test_a_configure_carries_both_launcher_entries(project):
    assert build_service.build(workspace=project.workspace) == 0

    configure = project.commands[0]
    entries = [part for part in configure if part.startswith("-DCMAKE_CXX_")]
    assert sorted(entry.split("=", 1)[0] for entry in entries) == [
        "-DCMAKE_CXX_COMPILER", "-DCMAKE_CXX_COMPILER_LAUNCHER", "-DCMAKE_CXX_LINKER_LAUNCHER"]
    assert all(str(build_admission.state_dir(project.tree_of("Debug")).as_posix()) in entry
               for entry in entries if "LAUNCHER" in entry)


def test_the_compile_runs_at_the_hardware_thread_count(project, monkeypatch):
    monkeypatch.setattr(build_admission, "hardware_threads", lambda: 7)

    assert build_service.build(workspace=project.workspace) == 0

    assert value_after(project.commands[-1], "--parallel") == "7"


def test_a_build_with_a_report_prints_it_and_writes_it_into_the_tree(project):
    tree = project.configure_tree("Debug")

    assert build_service.build(report=True, workspace=project.workspace) == 0

    assert any(line.startswith("Report: ") for line in project.console.texts("info"))
    assert (tree / "build_report.json").is_file()


def test_a_build_without_a_report_prints_none(project):
    tree = project.configure_tree("Debug")

    assert build_service.build(workspace=project.workspace) == 0

    assert not (tree / "build_report.json").exists()


def test_build_configures_an_empty_tree_then_compiles(project):
    assert build_service.build(BuildType.RELEASE, workspace=project.workspace) == 0

    configure, compile_ = project.commands
    assert is_configure(configure) and is_compile(compile_)
    assert "-DCMAKE_BUILD_TYPE=Release" in configure
    assert "-DSP_SANITIZE=" in configure
    assert "-DCMAKE_CXX_COMPILER=clang++" in configure


def test_build_leaves_a_configured_tree_alone(project):
    project.configure_tree("Debug")

    assert build_service.build(workspace=project.workspace) == 0

    assert [is_compile(command) for command in project.commands] == [True]


def test_build_with_a_define_reconfigures(project):
    project.configure_tree("Debug")

    assert build_service.build(defines=["FOO=1"], workspace=project.workspace) == 0

    configure = project.commands[0]
    assert is_configure(configure) and value_after(configure, "-D") == "FOO=1"


def test_build_with_a_sanitizer_uses_its_own_tree(project):
    assert build_service.build(BuildType.DEBUG, sanitizer=Sanitizer.THREAD,
                               workspace=project.workspace) == 0

    configure = project.commands[0]
    assert Path(value_after(configure, "-B")) == project.tree_of("Debug", "tsan")
    assert "-DSP_SANITIZE=thread" in configure


def test_build_with_benchmarks_switches_them_on_and_reconfigures(project):
    project.configure_tree("Release")

    assert build_service.build(BuildType.RELEASE, benchmarks=True,
                               workspace=project.workspace) == 0

    configure = project.commands[0]
    assert is_configure(configure) and value_after(configure, "-D") == "SP_BUILD_BENCHMARKS=ON"


def test_build_without_benchmarks_switches_them_off(project):
    project.configure_tree("Release")

    assert build_service.build(BuildType.RELEASE, benchmarks=False,
                               workspace=project.workspace) == 0

    assert value_after(project.commands[0], "-D") == "SP_BUILD_BENCHMARKS=OFF"
