# test_layering_table.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests that the tier order in cmake/SushiProfilerTiers.cmake matches the layering checker's copy."""

from __future__ import annotations

import importlib.util
import re
import unittest
from pathlib import Path
from types import ModuleType

K_REPOSITORY = Path(__file__).resolve().parents[2]
K_CMAKE_TIERS = K_REPOSITORY / "cmake" / "SushiProfilerTiers.cmake"
K_SETTINGS = K_REPOSITORY / "tools" / "settings.py"
K_TIER_LIST = re.compile(r"set\(SUSHIPROFILER_TIER_ORDER([^)]*)\)")


def cmake_tier_order(text: str) -> tuple[str, ...]:
    """Returns the tier names the CMake table lists, lowest first.

    Raises:
        AssertionError: the text holds no SUSHIPROFILER_TIER_ORDER list.
    """
    match = K_TIER_LIST.search(text)
    if match is None:
        raise AssertionError("cmake/SushiProfilerTiers.cmake has no SUSHIPROFILER_TIER_ORDER list")
    return tuple(match.group(1).split())


def load_settings(path: Path) -> ModuleType:
    """Returns the settings file at *path*, loaded as a module, as the layering checker reads it."""
    spec = importlib.util.spec_from_file_location("sushiprofiler_tools_settings", path)
    if spec is None or spec.loader is None:
        raise AssertionError(f"{path} cannot be loaded as a module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CmakeTierOrderTest(unittest.TestCase):
    """Reads the tier list out of the text of the CMake table."""

    K_TEST_SIZE = "small"

    def test_the_list_is_read_in_the_order_it_is_written(self) -> None:
        """The names between the parentheses come back lowest first."""
        text = "# tiers\nset(SUSHIPROFILER_TIER_ORDER\n    foundation\n    capture\n    tools)\n"
        self.assertEqual(cmake_tier_order(text), ("foundation", "capture", "tools"))

    def test_a_table_without_the_list_is_refused(self) -> None:
        """A text that holds no SUSHIPROFILER_TIER_ORDER list raises."""
        with self.assertRaises(AssertionError):
            cmake_tier_order("set(OTHER a b)\n")


class LayeringTableTest(unittest.TestCase):
    """Pins the tier order to one value in two places."""

    K_TEST_SIZE = "medium"

    def test_checker_order_matches_cmake_table(self) -> None:
        """K_TIER_ORDER of tools/settings.py names the CMake table's tiers in the same order."""
        cmake_order = cmake_tier_order(K_CMAKE_TIERS.read_text(encoding="utf-8"))
        self.assertEqual(cmake_order, load_settings(K_SETTINGS).K_TIER_ORDER)


if __name__ == "__main__":
    unittest.main()
