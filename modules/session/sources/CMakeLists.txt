# CMakeLists.txt
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.

sushiprofiler_add_module(
    NAME sources TIER session
    SOURCES
        memory_source.cpp
        source_context.cpp
        span_sink.cpp
    DEPENDS version events record sites)
