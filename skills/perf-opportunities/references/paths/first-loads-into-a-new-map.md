# First loads into a new map

Problem: Load missing entries of a new map when many callers come at the same moment.

Search words: striped, coalesce, thundering herd, single flight

## Versions

- **A**: the map starts with two bins, each with a lock, and a load runs while its bin is locked
- **B**: the same with 16 bins from the start
- **C**: the same with 128 bins, made for the expected number of entries
- **D** `varnish-144` + `jemalloc-092`: the bin is locked only to put in a placeholder; the load runs without a lock, and callers of the same key wait at the placeholder
- **E** `rocksdb-106`: a fixed number of locks for loads beside the map; after taking its lock the caller looks again before it loads

## Go straight to

- threads: many callers at once; use: time until all have their value (fewest model ms): **D** (`varnish-144` + `jemalloc-092`). Gain over A 5.1-35x, B 2.1-7.9x, C 1.21-3.1x, E 2.1-7.9x.
- use: a store to another key must not wait for a load (fewest model ms): **E** (`rocksdb-106`).
- use: the size of an empty map counts (fewest bytes): **A**. Gain over B 8.0x, C 64x, D 1.00x, E 9.0x.

## Notes

- See the path `expired-hot-key` if one value that many ask for expires, and its old copy could still be used.
- The times come from a counted model: a load takes a fixed time, all other work nothing.
- A load that fails must take its placeholder out again and wake the callers that wait there.
