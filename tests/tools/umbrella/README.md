# tests/tools/umbrella

The check of `SushiProfiler/SushiProfiler.hpp`: `compile_SushiProfiler.cpp` includes the umbrella header
alone and `static_assert`s one public name of each of the json, events, collector, config and record
modules and the version. The header has no runtime promise, so no test runs; the build compiles the file.

`compile_SushiProfilerTesting.cpp` checks the same way that `SushiProfiler/SushiProfilerTesting.hpp`
alone gives each of the six in-memory stand-ins: the manual tick source and poll clock, and the memory
contributor, record writer, source and stream writer.
