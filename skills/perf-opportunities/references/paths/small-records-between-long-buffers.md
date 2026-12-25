# Small records between long buffers

Problem: Many delay lines have a small record and a long buffer each; every step moves the counters of all records, and few lines touch their buffer.

Search words: soa, hot cold, cache line, struct of arrays

## Versions

- **A**: record, buffer, record, buffer and so on lie one after the other in one block
- **B** `varnish-038`: all records come first, then all buffers. Needs a storage order of its own.
- **C** `varnish-038` + `rocksdb-162`: the same, but every record has 128 bytes to itself. Needs a storage order of its own.
- **D** `jemalloc-038`: record and buffer stay together, but each pair starts a changing number of cache lines later

## Go straight to

- threads: one; shape: record and buffer together are a multiple of 4 KB long: **D** (`jemalloc-038`). Gain over A 2.2-20x, B 0.65-2.2x, C 0.79-1.98x. Slower than B in "256 lines of 4064 bytes, none is due" (compiled with AVX-512), C in "256 lines of 4064 bytes, none is due" (compiled for plain x86-64).
- threads: one; shape: another length: **B** (`varnish-038`). Gain over A 0.96-2.9x, C 0.97-1.32x, D 0.97-3.2x.
  - If the storage order is given: **A**. Gain over D 0.83-2.7x. Slower than D in "256 lines of 16384 bytes, one in ten is due" (compiled for plain x86-64).
- threads: several; shape: record and buffer together are a multiple of 4 KB long; order: neighbouring records belong to different threads: **D** (`jemalloc-038`). Gain over A 1.45-20x, B 6.0-11x, C 1.07-1.21x.
- threads: several; shape: record and buffer together are a multiple of 4 KB long; order: each thread has a range of records: **D** (`jemalloc-038`). Gain over A 1.11-25x, B 0.97-1.30x, C 1.00-2.4x.
- Anything else: **D** (`jemalloc-038`), the best over all measured cases without special needs. Gain over A 0.37-25x. Slower than A in "16 lines of 1024 bytes, each is due" (compiled with AVX-512).

## Notes

- See the path `state-of-many-connections` if the records stand side by side, without long buffers between them.
- At a multiple of 4 KB all records of A fall into the same few places of the first cache and push each other out.
- D needs up to 1 KB more for each pair.
- With 4,096 lines of 4 KB the time of D changed from run to run: it was ahead of B in some runs if lines are due, and behind B if none is due.
- With several threads only pairs of 4 KB were measured.
