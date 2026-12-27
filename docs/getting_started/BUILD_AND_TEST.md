# Building and testing

`sp` builds, tests and checks SushiProfiler. Install it from the checkout, or through SushiHub as
[`INSTALL.md`](INSTALL.md) describes:

```bash
pip install -e ./cli
```

Every build and test goes through `sp`; do not call CMake, Ninja or CTest yourself.

In PowerShell `sp` is the built-in alias of `Set-ItemProperty`; type `sushiprofiler`, the same
command under its full name, there.

## sp build

Configures the tree when it needs it, then builds the library target, the tests and the header
checks.

```bash
sp build                      # debug, in build/default-debug/
sp build --type release       # its own tree, build/default-release/
sp build --sanitize address   # ASan and UBSan, in build/asan-debug/
sp build --sanitize thread    # ThreadSanitizer, in build/tsan-debug/
sp build -D SP_BUILD_TESTS=OFF
sp build --keep-going         # after an error, go on with every step that does not need it
sp build --report             # also times the edges and the memory the build used
```

Every build type has a tree of its own, so switching types never recompiles one. A configure
of a tree under another type than its own is refused. Each configure installs the memory gate
of sushicore, and the compile runs the jobs of the `build_jobs` key in `cli/config.toml`, else
one per hardware thread; `--report` prints the edges
per kind, the slowest ones and the lowest free memory, and writes `build_report.json` into the
tree. Benchmarks measure the type that ships: `sp build --benchmarks --type release`, then
`sp bench`.

## sp test

Builds when needed, then runs the tests. The quarantined ones are left out. Without a label it runs `small`
and `medium`; `large` needs `--filter` or `--all`. CTest writes a JUnit file under the tree's `Testing` folder,
and a repository that carries the shared budget reader prints one budget line after the run.
A run with `--sanitize` judges no time limit, since the sanitizer slows every test; its oracle is
the sanitizer's report.

```bash
sp test                                # small and medium
sp test --label small --label medium   # what a pull request runs
sp test --filter 'sp_version_tests.small'  # ctest -R over the shard names
sp test --jobs 4                       # four tests at once
sp test --all                          # every size; the large ones need real hardware
sp test --package                      # also the consumer of the installed package
```

The cases of a program run in CTest tests named `<program>.<size>_shard_<i>of<N>`, so `--filter` is a
regex over those names; `tests/README.md` describes the shards.

`--package` installs the tree under its `package-prefix/` folder, builds `tests/package/` against it
and runs its one program.

## sp run

Runs a program the tree already holds. It does not build first; without the tree it names
`sp build` and exits 1.

```bash
sp run                                 # pick one of the built examples
sp run --pick --all                    # pick from every program, tests and benchmarks included
sp run sp_record                       # a program by name: an exact match, then a substring
sp run sushiprofiler_tests -- --gtest_filter='Small_Version.*'   # what follows `--` reaches it
```

A pick prints the examples the build registered, each with the `@brief` of its source, and a
tree that registers none lists every program; `--all` lists every program of any tree. With no
name, the pick runs.
`--type` and `--sanitize` choose the tree, as they do for `sp build`.

## sp clean

Says which build trees it would remove, with their sizes, and removes them only with `--yes`.
Without it nothing is removed and the exit code is 2, so a script that expected the trees gone
sees that they are not. `sp build` and `sp test` take no `--clean`: a build never removes a tree. One
configured with another generator, or for another source folder, is refused with a message that
names `sp clean`, because CMake cannot change either in place.

```bash
sp clean                              # list every tree, remove none
sp clean --yes                        # remove every tree
sp clean --type debug --yes           # remove build/default-debug only
sp clean --sanitize thread --yes      # remove the trees of one sanitizer
```

`--type` and `--sanitize` are repeatable. `--type` selects the plain tree of that type,
`--sanitize` the trees of that sanitizer, and with neither every tree is selected.

## sp check

Runs `python -m sushicore.tools check .` from the checkout root: every shared checker, the
repository's own checkers under `tools/` and the checker tests. `--report` and `--rule` run each
shared checker through its module instead, since the package command takes neither option.

```bash
sp check
sp check --report    # counts per rule, exit 0
```

## sp record

Reads run records with the `sp_record` program that `sp build` builds. Each command exits 1 when
a record is invalid, a check fails or two builds differ, and 2 on a usage error or a file that
cannot be read. `sp record` itself exits 1 when the build holds no `sp_record`.

```bash
sp record validate run.sprec.json
sp record show run.sprec.json --analysis breakdown --top 10
sp record compare before.sprec.json after.sprec.json
sp record check run.sprec.json budgets.json
```

The check file is a JSON array of checks; its format is in
`modules/record/checks/README.md`.

## sp docs bundle

Writes the archive `docs.sushisystems.io` reads, in `build/docs/bundle`; `docs/publish.toml`
lists what goes in.

```bash
sp docs bundle --release 0.1.0
```

## Choosing the compiler

`sp` builds with `cxx` from `cli/config.local.toml` or `SP_CXX`, else a clang++ on PATH, else
CMake's platform default. On Windows a clang++ needs the Visual Studio environment: set
`vs_vcvars` to `vcvars64.bat`, or run `sp` from a developer prompt with `SP_CXX=cl`.
