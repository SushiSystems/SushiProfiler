# test_testing.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests of `sp test`: what reaches ctest, and the consumer of the package."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest
from command_lines import is_compile, value_after
from sushicore.testing import TestLabel
from sushicore.testing.session import K_UNJUDGED_TEXT

from sushiprofiler.services import testing as testing_service
from sushiprofiler.services.sanitizer import Sanitizer

pytestmark = pytest.mark.medium


def test_the_build_jobs_key_is_the_count_of_a_compile_and_the_most_of_a_test_run(project):
    """Check that the key the --jobs help names is read; free memory may lower a test run further."""
    project.configure_tree("Debug")
    settings = replace(project.workspace.config, build_jobs=5)

    assert testing_service.test(workspace=replace(project.workspace, config=settings)) == 0

    compile_ = next(command for command in project.commands if "--build" in command)
    assert value_after(compile_, "--parallel") == "5"
    assert any("default 5" in text for text in project.console.texts("info"))


def test_test_selects_the_sizes_and_leaves_the_quarantined_out(project):
    project.configure_tree("Debug")

    assert testing_service.test(None, (TestLabel.MEDIUM, TestLabel.SMALL),
                                workspace=project.workspace) == 0

    ctest = project.commands[-1]
    assert value_after(ctest, "-L") == "^(small|medium)$"
    assert value_after(ctest, "-LE") == "^quarantined$"


def test_test_passes_the_filter_to_ctest(project):
    project.configure_tree("Debug")

    assert testing_service.test(filter="Small_.*", workspace=project.workspace) == 0

    assert value_after(project.commands[-1], "-R") == "Small_.*"


def test_test_passes_the_jobs_to_ctest(project):
    project.configure_tree("Debug")

    assert testing_service.test(jobs=4, workspace=project.workspace) == 0

    assert value_after(project.commands[-1], "--parallel") == "4"


def test_test_without_a_size_runs_small_and_medium(project):
    project.configure_tree("Debug")

    assert testing_service.test(workspace=project.workspace) == 0

    assert value_after(project.commands[-1], "-L") == "^(small|medium)$"


def test_test_refuses_an_unfiltered_large_run(project):
    project.configure_tree("Debug")

    assert testing_service.test(sizes=(TestLabel.LARGE,), workspace=project.workspace) == 2

    assert not any("-L" in command for command in project.commands)


def test_test_with_a_sanitizer_runs_its_tree_and_judges_no_time_limit(project):
    project.configure_tree("Debug", sanitize="thread", name="tsan")

    assert testing_service.test(sanitizer=Sanitizer.THREAD, workspace=project.workspace) == 0

    assert Path(value_after(project.commands[-1], "--test-dir")) == project.tree_of("Debug", "tsan")
    assert K_UNJUDGED_TEXT in project.console.texts("info")


def test_test_with_package_installs_then_builds_and_runs_the_consumer(project):
    project.configure_tree("Debug")

    assert testing_service.test(package=True, workspace=project.workspace) == 0

    install, configure, compile_, ctest = project.commands[-4:]
    prefix = value_after(install, "--prefix")
    assert "--install" in install and Path(prefix).name == "package-prefix"
    assert Path(value_after(configure, "-S")) == project.root / "tests" / "package"
    assert f"-DCMAKE_PREFIX_PATH={prefix}" in configure
    assert is_compile(compile_)
    assert Path(value_after(ctest, "--test-dir")).name == "package"
    assert any(part.startswith("-DCMAKE_CXX_COMPILER_LAUNCHER=") for part in configure)


def test_a_second_package_test_configures_the_consumer_tree_again(project):
    tree = project.configure_tree("Debug")
    consumer = tree / "package"
    consumer.mkdir()
    home = (project.root / "tests" / "package").as_posix()
    (consumer / "CMakeCache.txt").write_text(
        f"CMAKE_GENERATOR:INTERNAL=Ninja\nCMAKE_HOME_DIRECTORY:INTERNAL={home}\n",
        encoding="utf-8")

    assert testing_service.test(package=True, workspace=project.workspace) == 0
