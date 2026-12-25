# Addresses that may change in an update

Problem: Update an object when each allocation may start a clean-up that moves objects, so that an address found before may be wrong after it.

Search words: handle, moving gc, garbage collector

## Versions

- **A**: the address is looked up again after each allocation
- **B** `tigerbeetle-014`: a counter goes up with each clean-up; the address is looked up again only if the counter has changed
- **C**: links hold numbers; a table gives the present address for each number, and a clean-up corrects only the table
- **D** `scylladb-072`: a fixed reserve is filled first, then the update runs without a clean-up; if the reserve runs out, the update is undone and run again with a larger one
- **E** `scylladb-072`: exactly as much as the update needs is made free first, then it runs without a clean-up. Not if the need of an update is not known before it starts.

## Go straight to

- size: one allocation for each update: **E** (`scylladb-072`). Gain over A 1.31-3.0x, B 0.98-1.70x, C 1.38-2.8x, D 1.01-1.85x.
  - If the need of an update is not known before it starts: **B** (`tigerbeetle-014`). Gain over A 1.31-1.78x, C 1.40-1.85x, D 0.94-1.22x.
- size: several allocations for each update: **D** (`scylladb-072`). Gain over A 2.2-3.8x, B 1.10-1.36x, C 1.51-2.1x, E 0.70-1.17x. Slower than E in "200000 nodes, updates of 4 cells" (compiled with AVX-512).
- size: several allocations for each update, now and then hundreds: **E** (`scylladb-072`). Gain over A 2.2-3.1x, B 1.13-1.41x, C 1.48-2.6x, D 1.00-1.55x.
  - If the need of an update is not known before it starts: **B** (`tigerbeetle-014`). Gain over A 1.74-2.3x, C 1.30-1.83x, D 0.80-1.14x. Slower than D in "200000 nodes, updates of 4 cells, one in 100 with 300" (compiled for plain x86-64).
- Anything else: **D** (`scylladb-072`), the best over all measured cases without special needs. Gain over A 1.29-3.8x.

## Notes

- In D nothing may be seen from outside before the update is through, because it may run twice.
- In D and E no allocation after the reserve may start a clean-up by another way, for example from another thread.
- The counter in B must be wide enough never to come back to an old value: 64 bits.
- D and E as measured clean up until the reserve is full. If the memory cannot give that much, they never end: stop with an error when a clean-up frees nothing.
