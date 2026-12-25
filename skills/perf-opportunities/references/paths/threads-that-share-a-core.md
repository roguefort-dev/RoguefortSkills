# Threads that share a core

Problem: Choose the number of threads for a job on cores that offer two processors each.

Search words: smt, hyperthreading, physical cores, affinity, cpu count

## Versions

- **A**: one thread for each processor that the system names, so two on each core
- **B** `highway-106`: one thread for each core

## Go straight to

- use: the work waits for memory again and again, or for branches that cannot be foretold: **A**. Gain over B 1.66-1.97x.
- use: the work keeps the vector units busy, goes over a block of its own again and again, or adds up a long list: **A**. Gain over B 0.88-1.06x. Slower than B in "own block of 637 KB a piece, again and again" (compiled with AVX-512).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Measured on 4 cores that had nothing else to do, with work that keeps the vector units busy, walks along pointers, branches that cannot be foretold, a block of 22 or 637 KB for each thread, and a sum of 128 MB. Other work on the same cores was not timed.
- Two threads on a core were never twice as fast as one. Do not count them as two cores when the speed of a job is foretold.
- With a block of 637 KB for each thread, of which two do not fit into the cache of a core, the order of A and B changed between two runs.
