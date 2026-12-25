# Surplus blocks after a phase

Problem: A program works in phases, each with its own need of memory in blocks of 1 MB; decide after each phase which free blocks go back to the system.

Search words: madvise, purge, hysteresis, high water, page fault

## Versions

- **A**: after each phase all free blocks go back, with one call for each
- **B** `jemalloc-123`: the same, but neighbours go back in one call
- **C**: nothing is ever given back. Not if memory that is no longer needed must go back to the system.
- **D** `jemalloc-120`: a few blocks go back at a time, and only those that were free for two phases
- **E** `jemalloc-120` + `jemalloc-123`: the same, and neighbours go back in one call
- **F** `haproxy-074`: a slowly falling mean of the need is kept; after each phase the blocks above it go back

## Go straight to

- use: the work in all counts; shape: the need stays about the same, falls once for good, or is large in one phase of 40: **C**. Gain over A 25-80x, B 25-79x, D 7.1-70x, E 7.1-69x, F 1.27-68x.
  - If memory that is no longer needed must go back to the system: **F** (`haproxy-074`). Gain over A 1.18-44x, B 1.17-44x, D 1.03-14x, E 1.02-14x.
- use: the work in all counts; shape: the need goes up and down every 20 phases: **C**. Gain over A 103x, B 103x, D 58x, E 57x, F 89x.
  - If memory that is no longer needed must go back to the system: **D** (`jemalloc-120`). Gain over A 1.79x, B 1.78x, E 0.99x, F 1.54x.
- use: the memory held beyond the need counts (fewest MB): **A**.
- Anything else: **F** (`haproxy-074`), the best over all measured cases without special needs. Gain over A 1.16-44x.

## Notes

- See the path `pool-after-a-peak` if buffers of a few KB are kept for single requests.
- Nothing was timed: the program counts the calls and blocks and multiplies them by assumed costs, 2 us for a call, 30 us to give back a block and 150 us to get one back.
- C, D and E do no work in the pause behind a phase; A, B and F do it all there.
- Not exactly the same result: within the blocks that are held between the phases.
