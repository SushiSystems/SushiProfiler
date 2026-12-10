# CMakeLists.txt
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.

# CMakeLists.txt

sushiprofiler_add_module_tests(
    MODULE umbrella
    SOURCES
        compile_SushiProfiler.cpp
        compile_SushiProfilerTesting.cpp)
