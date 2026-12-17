# Build throughput

**Status:** Open — phases 1-4 to be verified
**About:** SushiBuild policy adoption, single-compile library targets, opt-in header checks, shared PCH and unity test batching
**Modules:** `cmake`

## Problem

SushiProfiler sits alongside SushiLog at the base of the SushiStack, so every consumer repository
imports its package. Although SushiProfiler contains 85 library source files and 107 test source
files, its `build/pkg-ff7425502c8c` Release package compiles **269 object files** (12.8 CPU-min,
mean 2.8 s, max 10.1 s in `roofline_analysis.cpp`), a **3.2× compile multiplier** caused by three
build-system defects:

1. **Double compilation of all 84 library sources.** `cmake/SushiProfilerLibrary.cmake` passes
   `SUSHIPROFILER_SOURCES` twice to `add_library`: once into `sushiprofiler` (`SHARED`, with
   `SUSHIPROFILER_EXPORTS`) and once into `sushiprofiler_static` (`STATIC`, with
   `SUSHIPROFILER_STATIC`), creating 168 compiled objects from 84 files.
2. **101 unconditional header-check compiles in every build.** `cmake/SushiProfilerModule.cmake`
   calls `sushiprofiler_add_header_check()` unconditionally in `sushiprofiler_add_module()`,
   compiling 101 generated `header_check/*.cpp` units even inside downstream `pkg-*` Release builds.
3. **Duplicated CMake policy, zero PCH and zero unity test batching.** `CMakeLists.txt` required
   CMake 3.21 and kept a local ABI-pinning module alongside
   `cmake/SushiProfilerBuildPolicy.cmake` instead of `include(SushiBuild)` (`build-throughput`,
   boundary 6). All 107 test translation units compile individually with zero PCH and zero unity
   batching.

## Solution

Adopt `include(SushiBuild)` from `sushicore`, gate standalone header checks behind an opt-in
option, compile visibility-invariant library implementation units once in a shared `OBJECT`
library, and enable reused precompiled headers and unity test batching.

- Upgrade `CMakeLists.txt` to CMake 3.29 and call `include(SushiBuild)` (`sushi_build_policy()`,
  `sushi_pin_abi()`, `sushi_sanitizers()`), removing local copies of ABI pinning and sanitizer
  definitions.
- Gate `sushiprofiler_add_header_check()` behind `SP_HEADER_CHECKS` defaulting to `OFF` through
  `sushicore`'s shared header-check module, eliminating 101 compiles from every default and `pkg-*`
  build while keeping CI verification intact.
- Gate `sushiprofiler_static` behind `SP_BUILD_STATIC` (default `ON`). Sharing one `OBJECT` library
  across `sushiprofiler` (`SHARED`) and `sushiprofiler_static` (`STATIC`) was ruled out because
  SushiProfiler's implementation units transitively include `SUSHIPROFILER_API`, embedding Windows
  `.drectve /EXPORT` directives when `SUSHIPROFILER_EXPORTS` is set. Consumers that only link
  `SushiProfiler::SushiProfiler` can set `-DSP_BUILD_STATIC=OFF` to skip the duplicate static build.
- Apply a precompiled header on `sushiprofiler` / `sushiprofiler_static`, one donor PCH
  (`sushiprofiler_test_pch`, linking `SushiProfiler::SushiProfiler` and `GTest::gtest_main`) reused
  across test targets via `REUSE_FROM`, and `sushi_unity_tests()` (batch size 8) with explicit
  `UNITY_SKIP` entries for the four test files with colliding anonymous-namespace helpers or
  allocation-counter hooks (`zones`, `json`, `record`).

## Literature review

- **John Lakos, *Large-Scale C++ Software Design* (Addison-Wesley, 1996).** Physical separation
  between compiled object libraries and packaged shared/static artifacts eliminates redundant
  recompilation.
- **CMake `target_precompile_headers` (`REUSE_FROM`) and `UNITY_BUILD`**
  ([cmake.org](https://cmake.org/cmake/help/latest/prop_tgt/UNITY_BUILD.html)). Taken: batching
  pure-host test units in groups of eight and sharing one donor PCH per flag group.

## Design

### SOLID boundaries

- **Single Responsibility (compilation vs. packaging).** Because SushiProfiler's implementation
  units transitively include `SUSHIPROFILER_API`, sharing compiled `.obj` files between `SHARED`
  and `STATIC` leaks Windows `.drectve /EXPORT` directives into the static archive. Gating
  `sushiprofiler_static` behind `SP_BUILD_STATIC` cleanly separates optional static packaging from
  the shared library build.
- **Single Responsibility (verification vs. build).** Standalone per-header compile checks belong
  behind `SP_HEADER_CHECKS` (default `OFF`) and run in CI or explicit verification builds rather
  than every consumer package build.
- **Dependency Inversion (shared build policy).** `include(SushiBuild)` supplies `LLD` linking,
  `-gline-tables-only`, CRT/STL ABI pinning, sanitizers, PCH reuse and unity test helpers in one
  place; `cmake/` retains only `SushiProfilerTiers.cmake`, `SushiProfilerModule.cmake` and package
  install rules.

### Alternatives set aside

- **Removing `sushiprofiler_static`.** Rejected because plugins that must keep a private collector
  require the static archive (`cmake/SushiProfilerLibrary.cmake`).
- **Batching library sources with `UNITY_BUILD`.** Rejected so incremental edits to one analysis or
  capture `.cpp` file recompile only that file; unity batching applies to test targets only.

## Phases

| Id | Phase | State |
| --- | --- | --- |
| 1 | Adopt include(SushiBuild) on CMake 3.29 and remove duplicated ABI pinning, linker and build-policy files | building |
| 2 | Gate standalone header checks behind SP_HEADER_CHECKS OFF via SushiHeaderChecks | building |
| 3 | Share visibility-invariant sources through an object library across sushiprofiler and sushiprofiler_static | building |
| 4 | Enable reused precompiled headers and unity batching for test targets | building |

## Open questions

- **Option to omit `sushiprofiler_static` in consumer `pkg-*` builds.** Confirm whether consumer
  package builds that only link `SushiProfiler::SushiProfiler` should build `sushiprofiler_static`
  only when requested.
