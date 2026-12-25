# sanitizer.py
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Names the sanitizer builds `sp build --sanitize` accepts."""

from __future__ import annotations

import enum


class Sanitizer(str, enum.Enum):
    """Names the sanitizer builds `--sanitize` accepts; each is an SP_SANITIZE value."""

    ADDRESS = "address"
    THREAD = "thread"
