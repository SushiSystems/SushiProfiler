# CMakeLists.txt
# SushiProfiler - https://github.com/SushiSystems/SushiProfiler
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.

cmake_minimum_required(VERSION 3.29)

set(SP_CMAKE_DIR "${CMAKE_CURRENT_SOURCE_DIR}/cmake")

# Locate sushicore's CMake module folder when configured outside CMakeDriver.
set(_sushiprofiler_has_sushibuild FALSE)
foreach(_dir IN LISTS CMAKE_MODULE_PATH)
    if(EXISTS "${_dir}/SushiBuild.cmake")
        set(_sushiprofiler_has_sushibuild TRUE)
        break()
    endif()
endforeach()
if(NOT _sushiprofiler_has_sushibuild)
    find_package(Python 3.11 QUIET COMPONENTS Interpreter)
    if(Python_Interpreter_FOUND)
        execute_process(
            COMMAND "${Python_EXECUTABLE}" -c
                    "import sushicore.cmake_modules as m; print(m.K_CMAKE_MODULES.as_posix())"
            OUTPUT_VARIABLE _sushicore_cmake_dir
            RESULT_VARIABLE _sushicore_cmake_rc
            OUTPUT_STRIP_TRAILING_WHITESPACE)
        if(_sushicore_cmake_rc EQUAL 0 AND EXISTS "${_sushicore_cmake_dir}/SushiBuild.cmake")
            list(APPEND CMAKE_MODULE_PATH "${_sushicore_cmake_dir}")
        endif()
    endif()
endif()

include(SushiBuild)
sushi_vcpkg_disable_applocal()
sushi_toolchain_bootstrap()

include("${SP_CMAKE_DIR}/SushiProfilerOptions.cmake")

project(SushiProfiler VERSION 0.5.2 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

sushi_build_policy()
sushi_pin_abi()
include("${SP_CMAKE_DIR}/SushiProfilerBuildPolicy.cmake")
include("${SP_CMAKE_DIR}/SushiProfilerRuntimeFiles.cmake")
include("${SP_CMAKE_DIR}/SushiProfilerModule.cmake")
include("${SP_CMAKE_DIR}/SushiProfilerLibrary.cmake")
include("${SP_CMAKE_DIR}/SushiProfilerInstall.cmake")
include("${SP_CMAKE_DIR}/SushiProfilerTests.cmake")

add_subdirectory(modules)
sushiprofiler_compose_library()

if(SP_INSTALL)
    sushiprofiler_install_package()
endif()

if(SP_BUILD_APPLICATIONS)
    add_subdirectory(applications)
endif()

if(SP_BUILD_TESTS)
    add_subdirectory(tests)
endif()
