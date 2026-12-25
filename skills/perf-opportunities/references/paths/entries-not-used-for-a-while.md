# Entries not used for a while

Problem: A cache drops the entries that were not used for some time.

Search words: ttl, clock, expire, sweep, second chance

## Versions

- **A**: a time in each entry, set at each use; a pass over all entries looks for old ones
- **B**: the same, but the time is stored only when it is clearly older
- **C** `victoriametrics-039`: a current and a previous map; hits in the previous one are copied forward, and after a while the previous one is dropped. Takes more memory.
- **D** `victoriametrics-039`: the same, but the old map is emptied and used again. Takes more memory.
- **E** `h2o-062`: a list in order of last use, dropped from its old end
- **F** `embree-026`: a ring of 8 segments; an entry counts as gone when its segment is old, nothing is taken out. Not if an entry in use must not be dropped.
- **G** `folly-021`: a time in each entry; the pass runs only when a quarter of the entries may be old

## Go straight to

- use: the time for a look-up counts: **G** (`folly-021`). Gain over A 1.02-1.96x, B 1.04-2.1x, C 1.07-1.73x, D 0.93-1.51x, E 1.17-2.4x, F 1.18-3.7x.
- use: no single look-up may take long (fewest microseconds): **F** (`embree-026`). Gain over A 1.38-68x, B 1.31-69x, C 1.23-50x, D 1.21-52x, E 1.22-52x, G 1.15-134x.
  - If an entry in use must not be dropped: **E** (`h2o-062`). Gain over A 1.14-1.32x, B 1.07-1.34x, C 0.97-1.02x, D 0.97-1.01x, G 0.94-2.6x.
- use: the number of entries held counts (fewest entries): **E** (`h2o-062`). Gain over A 1.03-1.13x, B 1.03-1.13x, C 1.47-2.0x, D 1.47-2.0x, F 1.13-4.0x, G 1.09-1.18x.

## Notes

- G drops nothing as long as the number of entries does not grow.
- Not exactly the same result: within how long an unused entry stays, and F may drop one that is in use: it counts from the insertion.
