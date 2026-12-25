# cli

The `sp` command line interface. `sushiprofiler/cli.py` parses the commands `build`, `test`,
`bench`, `run`, `clean` and `check` and the `record` group, and a module of
`sushiprofiler/services/` does the work of each. It also registers sushicore's shared `package`
command. The `docs` group, with its one command `bundle`, the config loader, the console, the
process runner and the CMake driver come from sushicore, at the version `pyproject.toml` pins.
`tests/` is the pytest suite:
`cd cli && python -m pytest tests -q`.

## config.py

Configuration is layered, lowest precedence first: built-in defaults, `config.toml`,
`config.local.toml`, then `SP_*` environment variables such as `SP_CXX`. SushiProfiler pins no
toolchain: `sp` builds with the pinned `cxx`, else a clang++ on PATH, else CMake's platform
default. A found compiler with a found ninja takes the Ninja generator; with no compiler CMake
chooses its own.

Inside a SushiHub workspace the workspace's shared configuration is layered into this one. The
workspace is the folder `SUSHISTACK_HOME` names, else the one the module's `[link]` pointer
names, else the nearest parent holding `.sushistack`. A standalone checkout has none and reads
only its own files.

## host.py

The `Host` port is how `sp` reads the environment and finds an executable: `environment()` (a copy)
and `which(name)`. `host_system.py` answers it from `os.environ` and `shutil.which`;
`host_memory.py` answers it from two maps, for tests. `Config.resolved_compiler`, `resolved_ninja`,
`resolved_generator`, `is_multi_config` and `env.load_build_env` take a `host`; none means the
system one.

## Package contract

SushiCore builds a SushiProfiler package for a consumer by running `sp build --type <type>
--build-dir build/pkg-<id> --lean` and then `sp package --build-dir build/pkg-<id> --prefix <p>
--no-archive --force` in this checkout. `--build-dir` names the tree below the checkout. `--lean`
builds no tests, applications or benchmarks (`SP_BUILD_TESTS`, `SP_BUILD_APPLICATIONS` and
`SP_BUILD_BENCHMARKS` off) and refuses `--benchmarks`. `build` always passes the tests and the
applications switches, so a tree switches between the two by reconfiguring. `package` is
sushicore's shared command. `SUSHISTACK_CXX` names a compiler that outranks the configured one.
`cli/sushistack.deps.toml` names this CLI in `[module] cli`.

## console.py

The console is built on first use, through sushicore's `LazyConsole`. Building it needs this
repository's `cli/` folder, so building it at import time would make `sp --help` fail outside a
checkout. `wired()` returns that `LazyConsole` without building it, so a test can check what the
module wires.

## env.py

With a compiler found, cmake and ctest run under the environment of the host (the process's), with the compiler's
folder first on PATH unless PATH finds that compiler by itself, its `lib` folder on
`LD_LIBRARY_PATH` outside Windows, and, on Windows with `vs_vcvars` set, the Visual Studio
environment that `vcvars64.bat` produces, cached in the build tree. sushicore's `CompilerBuildEnv`
composes it. A compiler in `/usr/bin` or `/bin`, and one named without a path, add no folder.

## services/

| Module | Holds |
| --- | --- |
| `build.py`, `cmake_steps.py` | `sp build`: when a tree needs a configure, the arguments of this machine, the two cmake steps |
| `testing.py`, `package_check.py` | `sp test`, and the consumer of `sp test --package` |
| `bench.py`, `record.py`, `run.py`, `check.py` | `sp bench`, the `sp record` group, `sp run` and `sp check` |
| `checkers.py`, `clean_target.py` | The shared checkers and their rules; what `sp clean` acts on |
| `build_type.py`, `sanitizer.py`, `build_trees.py`, `tree_switches.py` | The types, the sanitizers, the tree of each pair, the switches of its contents |
| `workspace.py`, `service_console.py` | What a service acts on and prints through |

Debug is the default type; `sp bench` runs the release one. A tree is `build/<name>-<type>`,
with the names `default`, `asan` and `tsan`, so each sanitizer and each type has a tree of its own
and switching rebuilds nothing. A configure refuses a tree configured as another type, and a
`-D CMAKE_BUILD_TYPE`; it also refuses a tree whose builds the owner stopped, and installs the
memory gate of sushicore (`build_admission`) with the compiler cache. The compile takes the jobs
of the `build_jobs` key, else one per hardware thread. `sp build --report` prints and writes the
report of the build.

`sp test` leaves the quarantined tests out. `sp test --package` installs the tree, builds
`tests/package/` against the install and runs its test. `sp build --benchmarks` turns on
`SP_BUILD_BENCHMARKS`, and `sp bench` runs every `sp_bench_*` program in
`build/default-release/benchmarks/Release/` in name order. `sp record show|compare|check|validate`
runs `sp_record` from `build/default-<type>/applications/<Config>/` in the current folder, so
relative record paths work, and exits with its code. `sp check` runs the shared checkers and, with
`--rule`, only those whose `--list-rules` names the rule.

Each command's function takes a `Workspace`: the root, the configuration, the console, the command
runner and, when given, the environment the commands run under. `sp` passes the checkout it runs in;
a test passes a scratch checkout over sushicore's `RecordingRunner` and `RecordingConsole`, which
start nothing.
