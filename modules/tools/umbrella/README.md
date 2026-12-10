# umbrella

`SushiProfiler/SushiProfiler.hpp`, which includes every public header of SushiProfiler except the
test stand-ins, so a consumer writes one include. It depends on every other module.

`SushiProfiler/SushiProfilerTesting.hpp` is the second umbrella, for a consumer's own tests. It
includes the in-memory stand-ins of a real part of the library: the manual tick source and poll
clock, and the memory contributor, record writer, source and stream writer. The production umbrella
does not include them, and the testing umbrella includes no other umbrella.

## The rule

1. No module header, module source or test includes an umbrella. Only the examples, the package
   consumer test and the umbrella compile tests may.
2. An umbrella carries declarations only. A header that `tools/settings.py` excludes stays out.
3. An umbrella includes no other umbrella.
4. Every public header that is not excluded is in an umbrella.

`python -m sushicore.tools.layering.check_umbrella .` checks the four points.

The tests are in `tests/tools/umbrella/`.
