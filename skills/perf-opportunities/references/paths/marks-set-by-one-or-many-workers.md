# Marks set by one or many workers

Problem: Workers claim items; each item must be claimed exactly once.

Search words: fetch-add, compare-and-swap, mark bit

## Versions

- **A**: an atomic compare-and-exchange for each item
- **B** `haproxy-105`: a second loop with plain loads and stores, taken when only one worker runs
- **C** `haproxy-111`: a plain load first; the exchange only if the item looks free
- **D** `haproxy-105` + `haproxy-111`: plain loop for one worker, load before the exchange for more
- **E** `golang-127`: one bit for each item in words beside the items; a plain load, then an atomic OR
- **F** `entt-069`: a build without atomics. Not if a second worker can ever run.

## Go straight to

- threads: one worker: **B** (`haproxy-105`). Gain over A 1.29-3.5x, C 0.99-3.5x, D 0.93-1.05x, E 0.96-3.5x, F 0.93-1.01x.
- threads: 2 to 8 workers; hits: all items are free: **A**. Gain over B 1.00-1.09x, C 1.07-1.53x, D 0.98-1.51x, E 1.42-19x.
- threads: 2 to 8 workers; hits: half or more are taken already: **C** (`haproxy-111`). Gain over A 0.93-2.7x, B 0.92-2.7x, D 0.96-1.08x, E 1.32-14x.
- Anything else: **D** (`haproxy-105` + `haproxy-111`), the best over all measured cases without special needs. Gain over A 0.66-3.5x. Slower than A in "4000 objects, all free, 8 workers" (compiled with AVX-512).

## Notes

- See the path `free-entry-claimed-by-several-workers` if each worker looks for any free entry of a table.
- The number of workers must be fixed before the plain loop starts.
- With several workers, A and B run the same code, and so do C and D.
- E puts the marks of 64 items into one word, so several workers write the same cache lines all the time.
- Not exactly the same result: within which worker gets an item.
