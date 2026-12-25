# Parallel call inside a parallel job

Problem: A part of a parallel job calls a routine that would like to use several threads itself.

Search words: thread pool, work stealing, deadlock, fork-join

## Versions

- **A**: the routine starts threads of its own inside each part
- **B** `openblas-085`: the routine sees that it runs inside a parallel job and uses one thread
- **C** `dav1d-077`: all parts hand their small parts to one team of threads
- **D**: the outer parts run one after the other, and each uses all threads inside

## Go straight to

- size: about 1,000 numbers for each part: **B** (`openblas-085`). Gain over A 1156-2999x, C 2.0-3.7x, D 3.3-8.2x.
- size: 30,000 numbers or more for each part; threads: at most half as many outer parts as threads in the team: **C** (`dav1d-077`). Gain over A 9.5-592x, B 1.10-3.8x, D 0.87-1.90x. Slower than D in "4 parts of 1000000" (compiled with AVX-512).
- size: 30,000 numbers or more for each part; threads: as many outer parts as threads in the team: **B** (`openblas-085`). Gain over A 5.4-868x, C 0.95-1.41x, D 0.90-3.0x.
- Anything else: **B** (`openblas-085`), the best over all measured cases without special needs. Gain over A 2.6-2999x.

## Notes

- See the path `tasks-that-make-tasks` if the inner work is not a parallel routine but new tasks for the same workers.
- The time is for sums of whole numbers. Sums of floats differ in the last bits when they are cut in another way.
- With one team, a part must not block while it waits for its small parts: it helps or gives its thread back.
- Measured with a team of 8 threads that wait without going to sleep.
