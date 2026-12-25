# test_checkers.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests how the rules of a checker are read."""

from __future__ import annotations

import pytest

from sushiprofiler.services import checkers as checkers_service

pytestmark = pytest.mark.medium


def test_rules_of_reads_the_list_rules_flag_of_a_module(tmp_path, monkeypatch):
    (tmp_path / "check_fake.py").write_text(
        "import sys\nif sys.argv[1:] == ['--list-rules']:\n    print('rule_a\\nrule_b')\n",
        encoding="utf-8")
    monkeypatch.setenv("PYTHONPATH", str(tmp_path))

    assert checkers_service.rules_of("check_fake") == frozenset({"rule_a", "rule_b"})
