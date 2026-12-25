# test_build_type.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests the build type a command takes when it is told one."""

from __future__ import annotations

import pytest

from sushiprofiler.services import build_type as build_type_service
from sushiprofiler.services.build_type import BuildType

pytestmark = pytest.mark.medium


@pytest.mark.parametrize("build_type", list(BuildType))
def test_a_requested_build_type_is_kept(build_type):
    assert build_type_service.resolve_build_type(build_type) == build_type
