# Architecture

SushiProfiler is a C++17 library in the namespace `SushiProfiler`. It depends on the C++
standard library and Threads, and on nothing else; GoogleTest builds the tests only. This page
describes the structure as it is. The modules the library will gain, and what they hold, are in
the design documents under `docs/design/`.

## Tiers

Modules sit in tiers, lowest first. `cmake/SushiProfilerTiers.cmake` states the order once, in
`SUSHIPROFILER_TIER_ORDER`; `tools/settings.py` holds the layering checker's copy.

| Tier | Modules today |
| --- | --- |
| `foundation` | `version`, `clock`, `events`, `json` |
| `capture` | `sites`, `rings`, `collector`, `zones`, `lock_wait`, `periods` |
| `record` | `record`, `record_json`, `statistics`, `analysis`, `record_writers`, `compare`, `checks` |
| `session` | `config`, `window`, `sources`, `environment`, `fold`, `live`, `stream_writers`, `registry`, `consumer`, `session` |
| `tools` | `umbrella`, `record_tool` |

A tier is the folder `modules/<tier>/`; it appears with its first module.

## The dependency rule

A module includes only modules of a lower tier, and only those it lists in its `DEPENDS`, or in
its `PRIVATE_DEPENDS` when only its `source/` files include them. Inside one tier, a module
includes another only along an edge that `SUSHIPROFILER_SAME_TIER_EDGES` in
`cmake/SushiProfilerTiers.cmake` lists. A lower tier never includes a higher one. Two layers hold
the rule.

- The build. `sushiprofiler_add_module` in `cmake/SushiProfilerModule.cmake` refuses a dependency
  that is not declared before its consumer, that the tier table does not list, that sits in a
  higher tier, or that sits in the same tier without a listed edge. A module's public include
  roots are those of its own and its `DEPENDS`, and each public header is compiled alone with
  them, so a header that includes any other module does not compile.
- The checker. `sushicore.tools.layering.check_layering` reads the same order and fails an upward
  include, an include of another module's `source/`, and an include the module did not declare.

The module `umbrella` sits in the top tier. Its `SushiProfiler.hpp` includes every public header of
the library except the in-memory test stand-ins, which its `SushiProfilerTesting.hpp` includes. Every
other module is in a lower tier, except `record_tool`, which it reaches through the same-tier edge
`umbrella record_tool`.

## The capture path

A program records through the macros of `zones`. Each call site builds its `Site` as a
`static constexpr` object beside a static `SiteHandle`, so nothing runs before the first record.
A record passes `Detail::admit` in `zones/admission.hpp`, in this order:

1. The gate: the collector's `is_recording()`, one relaxed load. A closed gate ends the record
   here. The macros record into the process-wide `Collector::instance()`, whose closed gate costs
   two loads; a zone or record function given a `Collector&` records into that one.
2. The site: `SiteRegistry::id_of` registers the handle on first use and is one acquire load
   after; the site's enable byte, which a `SiteFilter` sets by level and group, says whether it
   records.
3. The ring: the collector's `thread_ring()` returns the thread's `ThreadRing`.

A zone reads the collector's `stamp()` through its `TickSource`, TSC ticks when the counter is
invariant for the process-wide one, on entry and pushes one
24-byte `TraceEvent` on exit. Counters, values, instants, flows and caller-timed spans push one
event each. Period marks and lanes carry no site, so only the gate turns them off. A record above
its library's compiled level is compiled out and costs nothing.

One consumer calls `Collector::drain`, which moves each ring's events, drops and fill into a
`DrainBatch` with a calibration point and frees the rings of exited threads. The producers never
signal it; the consumer chooses its next poll from the fill.
`tests/capture/zones/benchmark_zones.cpp` measures the path.

## The session path

`Session::start` in `session` reads nothing itself: the host passes a `ProfilerConfig`, a `Registry`
and, when it owns one, the `Collector` to record into. The session makes the named sources and
writers from the registry, gathers the environment and build facts, opens the collector, installs a
`Window` on the configured timeline and starts a `Consumer`.

1. The window, a `PeriodObserver`, resumes and pauses the gate at each mark, so only the warm-up
   and active periods record.
2. The consumer drains the collector and hands each batch to a `PeriodAssembler`, which places
   events in periods by their begin time.
3. When a period closes, `fold_period` in `fold` turns its events into zone trees and sample
   series, each source adds its spans and facts through a `SpanSink`, and the `StreamWriterSet`
   writes the period to each enabled `StreamWriter`. The period joins the `RunRecord`, the
   `PeriodPublisher` of `live` publishes it to a `LiveChannel` while a `LiveView` exists, and the
   record is then trimmed to `record.keep_periods`.
4. `Session::pause` closes the zone gate through `Collector::hold` and logs the interval in a
   `PauseLog`, so period marks keep their boundaries and the periods that crossed the pause carry
   the fact `paused`.
5. `Session::stop` closes the collector, drains once more and returns the record;
   `Session::restart` starts the next run on the same object; `Session::report` runs the
   configured analyses and record writers over a record.

## The record path

The record tier reads a `RunRecord` and nothing live. `record_json` writes and reads it as
versioned JSON, refusing what it does not know with the path of the value. `subject_samples` in
`analysis` names every series a record holds; `AnalysisRunner` runs analyses from an
`AnalysisCatalog`, `compare_records` compares two records subject by subject, and `check` takes
each check's verdict. `run_record_tool` in `tools/record_tool` puts the four behind one command
line, which the program `applications/sp_record/` runs for `sp record`.

## Adding a module

A module is a folder `modules/<tier>/<module>/` with `include/SushiProfiler/<module>/`, a
`README.md` and a `CMakeLists.txt` that calls `sushiprofiler_add_module`, plus one line in
`SUSHIPROFILER_MODULE_TIERS`. Its tests go in `tests/<tier>/<module>/`, whose `CMakeLists.txt`
calls `sushiprofiler_add_module_tests`. A dependency is listed before its consumer in the table.
Neither `modules/CMakeLists.txt` nor `tests/CMakeLists.txt` changes: both walk the table.

## The library target

`sushiprofiler_compose_library` in `cmake/SushiProfilerLibrary.cmake` builds two targets from what
the modules recorded, each over every module's `source/` files and carrying the include roots of
every module and Threads. `SushiProfiler::SushiProfiler` is a shared library with hidden symbols,
exporting what `SUSHIPROFILER_API` marks (`SushiProfiler/version/export.hpp`), so every image of a
process reaches one collector. `SushiProfiler::SushiProfilerStatic` is a static library that defines
`SUSHIPROFILER_STATIC`, for a plug-in that keeps a collector of its own. A module with no sources
adds only its include root. `sushiprofiler_install_package` installs both as the package
`SushiProfiler`; `tests/package/` builds a consumer against that
install.

## The version

`modules/foundation/version/` holds the library version in `version.hpp`. Its `CMakeLists.txt`
stops the configure step when that number differs from the one `project()` declares in the root
`CMakeLists.txt`.
