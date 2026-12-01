# Changelog

## Unreleased

- 2026-12-02 — build: Asked the installed sushicore package for its cmake folder when the configure did not pass it, so a configure from a preset finds the test support module without the CLI (`cmake/SushiProfilerTests.cmake`).
- 2026-12-02 — cli: Made sp check run the package check command, and its report and rule options the shared checker modules, in place of checker files that no longer exist (`project.py`, `cli.py`, `test_project.py`).
- 2026-12-01 — cli: Required SushiCore 0.21.1, whose backlog keeps every entry in one table of B-<n> IDs (`cli/pyproject.toml`).

## v0.5.2 — 2026-11-24

- 2026-11-24 — cli: Required SushiCore 0.17.1 with no upper bound, so a SushiCore release no longer forces one of this library (`cli/pyproject.toml`).
