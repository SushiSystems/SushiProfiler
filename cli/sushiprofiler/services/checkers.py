# checkers.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Lists the shared checkers and the rules each one has."""

from __future__ import annotations

import subprocess
import sys


def package_checkers() -> tuple[str, ...]:
    """Returns the module of each checker ``sushicore.tools.check_all`` runs.

    The import reads the checkout's tools/settings.py, so it waits until a command needs it.
    """
    from sushicore.tools.check_all import K_CHECKERS, module_of
    return tuple(module_of(name) for name in K_CHECKERS)


def rules_of(module: str) -> frozenset[str]:
    """Returns the rule names the checker *module* prints for --list-rules."""
    listed = subprocess.run([sys.executable, "-m", module, "--list-rules"],
                            capture_output=True, text=True, check=False)
    return frozenset(listed.stdout.split()) if listed.returncode == 0 else frozenset()
