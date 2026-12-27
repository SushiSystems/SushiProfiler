# A session a tool reads while it runs

Part of [PROFILER](README.md). Why a running session can be read, paused and changed the way it can.
How to use it is in [`LIVE_VIEW.md`](../../guides/LIVE_VIEW.md).

An editor's profiler window redraws every frame from the newest closed period, keeps a history of a
few hundred frames, and starts and stops captures inside one long session.

## The view

| Decision | Reason |
| --- | --- |
| At each close the consumer publishes an immutable `ClosedPeriod` as a shared pointer, and readers copy the pointer | A reader never waits for a fold, and a period it holds does not change under it |
| `LiveView::latest()` is `std::atomic_load` on a `std::shared_ptr`, which takes a short lock of the standard library | C++17 has no lock-free atomic shared pointer; a hazard scheme would add a module and give the reader nothing |
| Names travel as a `NameSnapshot` that periods share until a name table grows | The tables only grow, so a reader needs no call into the collector |
| Nothing is published while no `LiveView` exists | A session nobody watches pays no copy per period and keeps its one wake-up a second |
| A capped period drops its shortest runs first and keeps the count of what it dropped | 2,048 runs of 40 bytes hold a period near 80 KB |
| Late and dropped counts are cumulative up to the close | A late event is counted after its period closed, so a count per period would be wrong when it is published |
| A close folds, collects, feeds the stream writers, appends to the record, publishes, then trims | `record.keep_periods` 0 still publishes, and no reader sees a period the writers do not have |

## Pausing and restarting

- The gate has two reasons to be closed: the window's `pause` and `resume`, and a person's `hold` and
  `release`. With one shared flag the window's next resume would undo the person's pause.
- A period mark is written during a hold. Without marks a pause would merge several periods into one.
- A pause is kept by the session as an interval, and a period that overlaps one carries the fact
  `paused`. `PeriodRecord` gains no field, so the record format does not change. A lane open across a
  hold lost its end event, so the end of a pause resets the lanes, as a gap of the window does.
- `Session::restart()` starts the next run on the same object. A view taken before `stop()` therefore
  goes on working, which a new `Session` from `start` could not give. Every timeline restarts at
  period 0, since the window's schedule counts from there.
- One mutex orders `pause`, `resume`, `set_writer_enabled`, `live`, `report`, `stop` and `restart`,
  because a window calls some of them while another thread stops the session.

## Work that arrives late

`Source::max_delay_ns()` states how late a source's work can come, and a period closes after the larger
of `buffers.linger_ms` and every source's delay. A GPU source that reads back three frames later is
collected whole, at the price of a view that lags by that wait. A delay above 60 s is refused at start,
since every event of the wait stays in memory.

## What a session keeps

- `record.keep_periods` absent keeps every period, 0 none, `N` the last `N`. The record grows to `2N`
  before it is trimmed, because erasing the front of a vector at each period costs its whole length.
- Only stream writers switch while a session runs. A record writer runs once, at stop.
- `window.active` takes `"all"`, and a `repeat` beside it is refused: a cycle that never ends has no
  second one.

## Names built at run time

`SP_COUNTER_NAMED_AT` and `SP_VALUE_NAMED_AT` are macros of their own, since `SP_COUNTER_AT` puts its
name into a `static constexpr Site`. Each distinct name becomes a site, so the record format holds no
new field. A `DynamicSiteTable` holds 4,096 names and refuses later ones, counting them: a name built
from a frame number would otherwise fill the registry the static sites share.
