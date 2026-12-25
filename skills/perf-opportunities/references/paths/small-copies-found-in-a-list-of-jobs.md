# Small copies found in a list of jobs

Problem: A loop goes through a list of copy jobs, checks and translates the address of each, writes a status for it and copies its bytes.

Search words: memcpy, prefetch, dma, scatter gather, burst

## Versions

- **A**: each piece is copied as soon as its job is read
- **B** `croaring-045`: pieces of up to 256 bytes are only noted, and copied in a loop of their own after the burst of 32 jobs; larger ones are copied at once. Not if a source may change, or a target must be ready, before the end of the burst.
- **C** `seastar-082`: the source of the job four places ahead is prefetched; each piece is copied at once
- **D** `croaring-045` + `seastar-082`: the pieces are noted and their sources prefetched at the same moment; copied after the burst. Not if a source may change, or a target must be ready, before the end of the burst.

## Go straight to

- size: sources in up to about 8 MB, which the caches hold: **A**. Gain over B 1.00-1.26x, C 0.96-1.15x, D 1.00-1.28x.
- size: sources in memory far larger than the caches, pieces of up to 64 bytes; use: little other work for each job: **D** (`croaring-045` + `seastar-082`). Gain over A 2.4-2.6x, B 1.70-1.73x, C 1.41-1.42x.
  - If a source may change, or a target must be ready, before the end of the burst: **C** (`seastar-082`). Gain over A 1.68-1.83x.
- size: sources in memory far larger than the caches, pieces of up to 64 bytes; use: more other work for each job, such as dozens of steps in a chain: **C** (`seastar-082`). Gain over A 1.24-1.48x, B 1.32-1.34x, D 1.02-1.03x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- In B and D another thread may be told that a job is done only after its bytes are copied, so publish the burst behind the second loop.
- C works out an address before the turn of its job: check it before it is used, and keep it, so that it is worked out only once.
- The sources of the test began on cache lines. A piece that crosses into another line needs a prefetch for that line, too.
- For pieces above 64 bytes from a large memory the runs disagreed; measure your own case.
