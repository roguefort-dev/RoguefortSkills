# Entries not used for a while

Problem: A cache drops the entries that were not used for some time.

Search words: ttl, clock, expire, sweep, second chance

## Versions

- **A**: a time in each entry, set at each use; a pass over all entries looks for old ones
- **B**: the same, but the time is stored only when it is clearly older
- **C** `victoriametrics-039`: a current and a previous map; hits in the previous one are copied forward, and after a while the previous one is dropped. Takes more memory.
- **D** `victoriametrics-039`: the same, but the old map is emptied and used again. Takes more memory.
- **E** `h2o-062`: a list in order of last use, dropped from its old end
- **F** `embree-026`: a table of fixed size with time cut into 8 segments; an entry counts as gone when its segment is old, nothing is taken out. Not if an entry in use must not be dropped. Takes more memory.
- **G** `folly-021`: a time in each entry; the pass runs only when a quarter of the entries may be old
- **H** `curl-073`: a table of fixed size with buckets of eight keys and their times; an old entry counts as missing when it is looked at, and a new one is written over the oldest. Not if an entry in use must not be dropped. Takes more memory.

## Go straight to

- use: the time for a look-up counts: **G** (`folly-021`). Gain over A 1.01-2.0x, B 1.06-2.1x, C 1.07-1.78x, D 0.94-1.53x, E 1.17-2.5x, F 1.37-3.8x, H 1.11-3.1x.
- use: no single look-up may take long (fewest microseconds): **F** (`embree-026`). Gain over A 1.32-69x, B 1.35-89x, C 1.26-61x, D 1.28-56x, E 1.34-66x, G 1.15-171x, H 1.00-1.10x.
  - If an entry in use must not be dropped: **C** (`victoriametrics-039`). Gain over A 1.03-1.36x, B 1.05-1.46x, D 0.92-1.18x, E 1.04-1.17x, G 0.91-2.8x.
    - If memory is tight: **E** (`h2o-062`). Gain over A 0.96-1.25x, B 0.93-1.35x, G 0.78-2.6x. Slower than G in "2000 in use, slow change, longest pause" (compiled with AVX-512).
- use: the number of entries held counts (fewest entries): **E** (`h2o-062`). Gain over A 1.03-1.13x, B 1.03-1.13x, C 1.47-2.0x, D 1.47-2.0x, F 1.13-4.0x, G 1.09-1.18x, H 1.29-4.3x.

## Notes

- G drops nothing as long as the number of entries does not grow.
- F and H never make a pass, but their tables must be large enough from the start; old entries stay in them until they are written over. If the buckets are large enough, H loses hardly any entry in use, F loses all of them again and again.
- Not exactly the same result: within how long an unused entry stays, and which used ones may go: B can drop one slightly early, F drops each at a fixed age, since it counts from the insertion, and H drops the oldest one of a full bucket.
