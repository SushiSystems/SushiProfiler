# Changelog

## Unreleased

- 2026-12-30 — deps: Raised `sushicore` to 0.32.0, whose `setup` installs intel/llvm v7.2.1 instead of a nightly (`cli/pyproject.toml`).
- 2026-12-30 — deps: Raised the `sushicore` that CI installs to 0.31.1 (`.github/constraints.txt`).
- 2026-12-27 — cli: Added `sp build --keep-going`, which goes on after an error with every step that does not need the failed one; it needs `sushicore` 0.31.1.
- 2026-12-27 — deps: Raised `sushicore` to 0.31.0, which reads both versions of a benchmark's results and leaves slowed rows out of a report (`cli/pyproject.toml`).
- 2026-12-25 — cli: Fixed `sp build` taking an older cmake from `/usr/bin` on Linux: the folder of a compiler that `PATH` finds stays in its place (`cli/sushiprofiler/env.py`).
- 2026-12-25 — cli: Raised sushicore to 0.29.3, which ends what a stopped command left running and never waits for a dead build edge (`cli/pyproject.toml`).
- 2026-12-25 — cli: Fixed `sp build` and `sp test` ignoring the `build_jobs` config key, and raised sushicore to 0.29.0 (`services/project.py`).
- 2026-12-25 — cli: Raised sushicore to 0.28.0 and took the compiler a package build hands down from it (`cli/sushiprofiler/config.py`).
- 2026-12-25 — cli: Removed `variable()` from the `Host` port, which nothing calls now (`cli/sushiprofiler/host.py`).
- 2026-12-25 — cli: Fixed the build report missing builds before which ninja rewrote its log (`cli/sushiprofiler/services/project.py`).
- 2026-12-23 — cli: Raised sushicore to 0.27.1 with the other repositories of the stack (`cli/pyproject.toml`).
- 2026-12-23 — tests: Fixed the tests building against a GoogleTest that only lies on `PATH`, such as a conda one (`cmake/SushiProfilerTests.cmake`).
- 2026-12-23 — cli: Raised sushicore to 0.27.0 with the other repositories of the stack (`cli/pyproject.toml`).
- 2026-12-23 — cli: Fixed a second `sp test --package` on one tree refusing its own consumer build as another checkout (`cli/sushiprofiler/services/project.py`).
- 2026-12-23 — cli: Raised sushicore to 0.26.0 with the other repositories of the stack (`cli/pyproject.toml`).
- 2026-12-22 — cli: Listed `backlog`, `design` and `map` under a Records panel on the help screen (`cli/sushiprofiler/cli.py`).
- 2026-12-17 — cmake: Adopted `SushiBuild` on CMake 3.29, gated header checks and static builds, added reused test PCH and unity batching, and removed the ABI-pinning shim; not built yet (`docs/design/BUILD_THROUGHPUT/README.md`).
- 2026-12-17 — cli: Raised sushicore to 0.25.8 with the other repositories of the stack (`cli/pyproject.toml`).
- 2026-12-17 — cli: Raised sushicore to 0.25.7, the first release that carries `sp map` (`cli/pyproject.toml`).
- 2026-12-17 — cli: Added `sp map`, which opens a zoomable map of the repository's modules and answers who depends on whom (`cli/`).
- 2026-12-15 — tooling: Required sushicore 0.25.4, whose unlinked checker leaves Unity projects out (`cli/pyproject.toml`, `tools/settings.py`).
- 2026-12-15 — tooling: Required sushicore 0.25.3, which reads binary Unity references and FindAssets type filters (`cli/pyproject.toml`, `tools/settings.py`).
- 2026-12-15 — tooling: Required sushicore 0.25.2, whose unlinked checker keeps each stack's rules in its adapters (`cli/pyproject.toml`, `tools/settings.py`).
- 2026-12-14 — ci: Pinned the sushicore every CI job installs to 0.25.1 (`.github/constraints.txt`).
- 2026-12-14 — tooling: Required sushicore 0.25.1, whose unlinked checker no longer reports vendored, harness, route and excused files (`cli/pyproject.toml`, `tools/settings.py`).
- 2026-12-14 — ci: Pinned the sushicore every CI job installs to 0.25.0 (`.github/constraints.txt`).
- 2026-12-14 — tooling: Required sushicore 0.25.0, whose `check` runs the unlinked checker (`cli/pyproject.toml`, `tools/settings.py`).
- 2026-12-11 — ci: Pinned the sushicore every CI job installs to 0.24.0 (`.github/constraints.txt`).
- 2026-12-10 — tooling: Required sushicore 0.24.0, which removes the pre-commit hook (`cli/pyproject.toml`, `tools/settings.py`).
- 2026-12-10 — tools: Removed the pre-commit hook; the checkers run through `python -m sushicore.tools check .` and CI, and the commit-msg hook stays (`tools/hooks/`).
- 2026-12-10 — docs: Rewrote the letter-coded design phases (P1, P2b, P2c, P3, P9) to the integer phases of PROFILER in status lines, work-folder plans and B-3 (`docs/design/PROFILER/README.md`).
- 2026-12-10 — tooling: Dropped the `Backlog:` commit line, set the tooling minimum to sushicore 0.23.0 and gave PROFILER six sections (`tools/settings.py`).
- 2026-12-06 — layering: Moved the six in-memory stand-ins of a test out of the umbrella into the testing umbrella (`modules/tools/umbrella/include/SushiProfiler/SushiProfilerTesting.hpp`).
- 2026-12-06 — layering: Checked the umbrella-header rule with `check_umbrella`, whose settings are in `tools/settings.py`.
- 2026-12-02 — build: Asked the installed sushicore package for its cmake folder when the configure did not pass it, so a configure from a preset finds the test support module without the CLI (`cmake/SushiProfilerTests.cmake`).
- 2026-12-02 — cli: Made sp check run the package check command, and its report and rule options the shared checker modules, in place of checker files that no longer exist (`project.py`, `cli.py`, `test_project.py`).
- 2026-12-01 — cli: Required SushiCore 0.21.1, whose backlog keeps every entry in one table of B-<n> IDs (`cli/pyproject.toml`).

## v0.5.2 — 2026-11-24

- 2026-11-24 — cli: Required SushiCore 0.17.1 with no upper bound, so a SushiCore release no longer forces one of this library (`cli/pyproject.toml`).
