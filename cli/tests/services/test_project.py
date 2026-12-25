# test_project.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the command lines the project service hands cmake, ctest and the checkers.

Every test runs against the `project` fixture, which records argv and starts no process.
"""

from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

import pytest

from sushicore import build_admission
from sushicore.errors import ConfigError

from sushiprofiler.services import project as project_service
from sushicore.testing import TestLabel
from sushicore.testing.session import K_UNJUDGED_TEXT
from sushiprofiler.services.project import BuildType, Sanitizer, Workspace

pytestmark = pytest.mark.medium


def _is_configure(command: list[str]) -> bool:
    """Returns whether a recorded command is a cmake configure."""
    return "-S" in command


def _is_compile(command: list[str]) -> bool:
    """Returns whether a recorded command is a cmake build."""
    return "--build" in command


def _value_after(command: list[str], flag: str) -> str:
    """Returns the argument that follows *flag* in *command*."""
    return command[command.index(flag) + 1]


@pytest.mark.parametrize("build_type", list(BuildType))
def test_a_requested_build_type_is_kept(build_type):
    assert project_service.resolve_build_type(build_type) == build_type


def test_a_build_without_a_type_configures_the_debug_tree(project):
    assert project_service.build(workspace=project.workspace) == 0

    configure, compile_ = project.commands
    assert "-DCMAKE_BUILD_TYPE=Debug" in configure
    assert Path(_value_after(configure, "-B")) == project.tree_of("Debug")
    assert Path(_value_after(compile_, "--build")) == project.tree_of("Debug")


@pytest.mark.parametrize("build_type, folder", [
    (BuildType.DEBUG, "default-debug"),
    (BuildType.RELEASE, "default-release"),
    (BuildType.RELWITHDEBINFO, "default-relwithdebinfo"),
])
def test_each_build_type_has_a_tree_of_its_own(project, build_type, folder):
    assert project_service.build(build_type, workspace=project.workspace) == 0

    assert Path(_value_after(project.commands[0], "-B")) == project.root / "build" / folder


def test_a_configure_of_another_type_into_a_tree_is_refused(project):
    project.configure_tree("Debug")

    with pytest.raises(ConfigError, match="Debug tree"):
        project_service.build(BuildType.RELEASE, defines=["A=1"], tree_path="build/default-debug",
                              workspace=project.workspace)

    assert project.commands == []


def test_a_tree_of_another_generator_is_refused_and_kept(project):
    tree = project.configure_tree("Debug")
    cache = tree / "CMakeCache.txt"
    cache.write_text(cache.read_text(encoding="utf-8").replace("=Ninja", "=Another Generator"),
                     encoding="utf-8")
    (tree / "object.o").write_text("", encoding="utf-8")

    with pytest.raises(ConfigError, match="`sp clean`"):
        project_service.build(BuildType.DEBUG, defines=["A=1"], workspace=project.workspace)

    assert project.commands == []
    assert (tree / "object.o").is_file()


def test_a_define_of_the_build_type_is_refused(project):
    with pytest.raises(ConfigError, match="CMAKE_BUILD_TYPE"):
        project_service.build(defines=["CMAKE_BUILD_TYPE=Release"], workspace=project.workspace)

    assert project.commands == []


def test_a_stopped_gate_refuses_the_configure(project):
    stop = build_admission.stop_file(project.tree_of("Debug"))
    stop.parent.mkdir(parents=True)
    stop.write_text("", encoding="utf-8")

    with pytest.raises(build_admission.BuildStoppedError):
        project_service.build(workspace=project.workspace)

    assert project.commands == []


def test_a_configure_carries_both_launcher_entries(project):
    assert project_service.build(workspace=project.workspace) == 0

    configure = project.commands[0]
    entries = [part for part in configure if part.startswith("-DCMAKE_CXX_")]
    assert sorted(entry.split("=", 1)[0] for entry in entries) == [
        "-DCMAKE_CXX_COMPILER", "-DCMAKE_CXX_COMPILER_LAUNCHER", "-DCMAKE_CXX_LINKER_LAUNCHER"]
    assert all(str(build_admission.state_dir(project.tree_of("Debug")).as_posix()) in entry
               for entry in entries if "LAUNCHER" in entry)


def test_the_compile_runs_at_the_hardware_thread_count(project, monkeypatch):
    monkeypatch.setattr(build_admission, "hardware_threads", lambda: 7)

    assert project_service.build(workspace=project.workspace) == 0

    assert _value_after(project.commands[-1], "--parallel") == "7"


def test_the_build_jobs_key_is_the_count_of_a_compile_and_the_most_of_a_test_run(project):
    """Check that the key the --jobs help names is read; free memory may lower a test run further."""
    project.configure_tree("Debug")
    settings = replace(project.workspace.config, build_jobs=5)

    assert project_service.test(workspace=replace(project.workspace, config=settings)) == 0

    compile_ = next(command for command in project.commands if "--build" in command)
    assert _value_after(compile_, "--parallel") == "5"
    assert any("default 5" in text for text in project.console.texts("info"))


def test_a_build_with_a_report_prints_it_and_writes_it_into_the_tree(project):
    tree = project.configure_tree("Debug")

    assert project_service.build(report=True, workspace=project.workspace) == 0

    assert any(line.startswith("Report: ") for line in project.console.texts("info"))
    assert (tree / "build_report.json").is_file()


def test_a_build_without_a_report_prints_none(project):
    tree = project.configure_tree("Debug")

    assert project_service.build(workspace=project.workspace) == 0

    assert not (tree / "build_report.json").exists()


def test_build_configures_an_empty_tree_then_compiles(project):
    assert project_service.build(BuildType.RELEASE, workspace=project.workspace) == 0

    configure, compile_ = project.commands
    assert _is_configure(configure) and _is_compile(compile_)
    assert "-DCMAKE_BUILD_TYPE=Release" in configure
    assert "-DSP_SANITIZE=" in configure
    assert "-DCMAKE_CXX_COMPILER=clang++" in configure


def test_build_leaves_a_configured_tree_alone(project):
    project.configure_tree("Debug")

    assert project_service.build(workspace=project.workspace) == 0

    assert [_is_compile(command) for command in project.commands] == [True]


def test_build_with_a_define_reconfigures(project):
    project.configure_tree("Debug")

    assert project_service.build(defines=["FOO=1"], workspace=project.workspace) == 0

    configure = project.commands[0]
    assert _is_configure(configure) and _value_after(configure, "-D") == "FOO=1"


def test_build_with_a_sanitizer_uses_its_own_tree(project):
    assert project_service.build(BuildType.DEBUG, sanitizer=Sanitizer.THREAD,
                                 workspace=project.workspace) == 0

    configure = project.commands[0]
    assert Path(_value_after(configure, "-B")) == project.tree_of("Debug", "tsan")
    assert "-DSP_SANITIZE=thread" in configure


def test_build_with_benchmarks_switches_them_on_and_reconfigures(project):
    project.configure_tree("Release")

    assert project_service.build(BuildType.RELEASE, benchmarks=True,
                                 workspace=project.workspace) == 0

    configure = project.commands[0]
    assert _is_configure(configure) and _value_after(configure, "-D") == "SP_BUILD_BENCHMARKS=ON"


def test_build_without_benchmarks_switches_them_off(project):
    project.configure_tree("Release")

    assert project_service.build(BuildType.RELEASE, benchmarks=False,
                                 workspace=project.workspace) == 0

    assert _value_after(project.commands[0], "-D") == "SP_BUILD_BENCHMARKS=OFF"


def test_bench_runs_every_benchmark_program_in_name_order(project):
    project.configure_tree("Release")
    folder = project.tree_of("Release") / "benchmarks" / "Release"
    folder.mkdir(parents=True)
    for name in ("sp_bench_zones.exe", "sp_bench_clock.exe", "sp_zones_tests.exe"):
        (folder / name).write_text("", encoding="utf-8")

    assert project_service.bench(workspace=project.workspace) == 0

    assert [Path(command[0]).name for command in project.commands] == [
        "sp_bench_clock.exe", "sp_bench_zones.exe"]


def test_bench_without_a_benchmark_program_fails_and_says_so(project):
    assert project_service.bench(workspace=project.workspace) == 1

    (message,) = project.console.texts("error")
    assert "sp build --benchmarks --type release" in message and project.commands == []


def test_bench_looks_in_the_release_tree_unless_told_another(project):
    folder = project.configure_tree("Debug") / "benchmarks" / "Debug"
    folder.mkdir(parents=True)
    (folder / "sp_bench_zones.exe").write_text("", encoding="utf-8")

    assert project_service.bench(workspace=project.workspace) == 1
    assert project_service.bench(BuildType.DEBUG, workspace=project.workspace) == 0


def test_record_runs_sp_record_of_the_asked_type_with_the_arguments(project):
    folder = project.configure_tree("Release") / "applications" / "Release"
    folder.mkdir(parents=True)
    (folder / "sp_record.exe").write_text("", encoding="utf-8")

    assert project_service.record(["validate", "run.json"], BuildType.RELEASE,
                                  workspace=project.workspace) == 0

    (command,) = project.commands
    assert Path(command[0]).name == "sp_record.exe" and command[1:] == ["validate", "run.json"]


def test_record_defaults_to_the_debug_tree(project):
    folder = project.configure_tree("Debug") / "applications" / "Debug"
    folder.mkdir(parents=True)
    (folder / "sp_record.exe").write_text("", encoding="utf-8")

    assert project_service.record(["validate", "run.json"], workspace=project.workspace) == 0


def test_record_without_the_program_fails_and_says_so(project):
    assert project_service.record(["validate", "run.json"], workspace=project.workspace) == 1

    (message,) = project.console.texts("error")
    assert "sp build" in message and project.commands == []


def test_test_selects_the_sizes_and_leaves_the_quarantined_out(project):
    project.configure_tree("Debug")

    assert project_service.test(None, (TestLabel.MEDIUM, TestLabel.SMALL),
                                workspace=project.workspace) == 0

    ctest = project.commands[-1]
    assert _value_after(ctest, "-L") == "^(small|medium)$"
    assert _value_after(ctest, "-LE") == "^quarantined$"


def test_test_passes_the_filter_to_ctest(project):
    project.configure_tree("Debug")

    assert project_service.test(filter="Small_.*", workspace=project.workspace) == 0

    assert _value_after(project.commands[-1], "-R") == "Small_.*"


def test_test_passes_the_jobs_to_ctest(project):
    project.configure_tree("Debug")

    assert project_service.test(jobs=4, workspace=project.workspace) == 0

    assert _value_after(project.commands[-1], "--parallel") == "4"


def test_test_without_a_size_runs_small_and_medium(project):
    project.configure_tree("Debug")

    assert project_service.test(workspace=project.workspace) == 0

    assert _value_after(project.commands[-1], "-L") == "^(small|medium)$"


def test_test_refuses_an_unfiltered_large_run(project):
    project.configure_tree("Debug")

    assert project_service.test(sizes=(TestLabel.LARGE,), workspace=project.workspace) == 2

    assert not any("-L" in command for command in project.commands)


def test_test_with_a_sanitizer_runs_its_tree_and_judges_no_time_limit(project):
    project.configure_tree("Debug", sanitize="thread", name="tsan")

    assert project_service.test(sanitizer=Sanitizer.THREAD, workspace=project.workspace) == 0

    assert Path(_value_after(project.commands[-1], "--test-dir")) == project.tree_of("Debug", "tsan")
    assert K_UNJUDGED_TEXT in project.console.texts("info")


def test_test_with_package_installs_then_builds_and_runs_the_consumer(project):
    project.configure_tree("Debug")

    assert project_service.test(package=True, workspace=project.workspace) == 0

    install, configure, compile_, ctest = project.commands[-4:]
    prefix = _value_after(install, "--prefix")
    assert "--install" in install and Path(prefix).name == "package-prefix"
    assert Path(_value_after(configure, "-S")) == project.root / "tests" / "package"
    assert f"-DCMAKE_PREFIX_PATH={prefix}" in configure
    assert _is_compile(compile_)
    assert Path(_value_after(ctest, "--test-dir")).name == "package"
    assert any(part.startswith("-DCMAKE_CXX_COMPILER_LAUNCHER=") for part in configure)

def test_a_second_package_test_configures_the_consumer_tree_again(project):
    tree = project.configure_tree("Debug")
    consumer = tree / "package"
    consumer.mkdir()
    home = (project.root / "tests" / "package").as_posix()
    (consumer / "CMakeCache.txt").write_text(
        f"CMAKE_GENERATOR:INTERNAL=Ninja\nCMAKE_HOME_DIRECTORY:INTERNAL={home}\n",
        encoding="utf-8")

    assert project_service.test(package=True, workspace=project.workspace) == 0


def test_check_runs_the_package_check_command_over_the_checkout(project):
    assert project_service.check(workspace=project.workspace) == 0

    assert project.commands == [
        [sys.executable, "-m", "sushicore.tools", "check", str(project.root)]]


K_MODULES = (
    "sushicore.tools.documentation.check_docs_layout",
    "sushicore.tools.logs.check_logging",
)


def _with_checkers(project, tables: dict[str, frozenset[str]]) -> Workspace:
    """Returns the workspace with two shared checkers, each listing the rules *tables* gives it."""
    return replace(project.workspace, checkers=lambda: K_MODULES,
                   list_rules=lambda module: tables.get(module, frozenset()))


def test_check_report_runs_each_shared_checker_module_with_report(project):
    space = _with_checkers(project, {})

    assert project_service.check(report=True, workspace=space) == 0

    assert project.commands == [
        [sys.executable, "-m", module, str(project.root), "--report"] for module in K_MODULES]


def test_check_with_a_rule_runs_only_the_checkers_that_list_it(project):
    space = _with_checkers(project, {"sushicore.tools.logs.check_logging": frozenset({"rule_x"})})

    assert project_service.check(rule="rule_x", workspace=space) == 0

    assert project.commands == [
        [sys.executable, "-m", "sushicore.tools.logs.check_logging", str(project.root),
         "--rule", "rule_x"]]


def test_check_with_an_unknown_rule_fails_and_says_so(project):
    space = _with_checkers(project, {})

    assert project_service.check(rule="rule_none", workspace=space) == 1

    assert project.console.texts("error") == ["no shared checker has the rule rule_none"]


def test_rules_of_reads_the_list_rules_flag_of_a_module(tmp_path, monkeypatch):
    (tmp_path / "check_fake.py").write_text(
        "import sys\nif sys.argv[1:] == ['--list-rules']:\n    print('rule_a\\nrule_b')\n",
        encoding="utf-8")
    monkeypatch.setenv("PYTHONPATH", str(tmp_path))

    assert project_service.rules_of("check_fake") == frozenset({"rule_a", "rule_b"})
