# Cache that fills up

Problem: A cache of computed entries has a fixed size; make room when it is full.

Search words: cache eviction, eviction, lru

## Versions

- **A**: all possible ids are visited and marked as absent
- **B** `sqlite-052`: a generation is counted up; an entry is there only if it carries the current one
- **C** `embree-026`: a ring of 8 segments; each entry carries the time of its segment, and the oldest segment is written over
- **D** `meshopt-013`: a counter of insertions; an entry is there while fewer insertions than the size of the cache came after it

## Go straight to

- size: everything that is asked for fits, so that the cache hardly ever fills: **A**. Gain over B 1.32-3.3x, C 1.34-2.3x, D 1.59-4.3x.
- size: room for about half of what is asked for: **D** (`meshopt-013`). Gain over A 0.83-1.79x, B 0.91-1.80x, C 0.88-1.14x. Slower than A in "262144 ids, room for half, window moves on, 30 steps to make one" (compiled with AVX-512), C in "262144 ids, room for half, window moves on, 30 steps to make one" (compiled with AVX-512).
- size: room for a small part of what is asked for: **A**. Gain over B 0.90-1.21x, C 0.90-1.12x, D 0.89-1.13x. Slower than B in "4096 ids, room for 1/16, window moves on, 30 steps to make one" (compiled for plain x86-64), D in "262144 ids, room for 1/16, some ids often, 300 steps to make one" (compiled with AVX-512). The ring and the counter (C and D) keep more entries, which pays only if an entry takes hundreds of steps to make, and then little.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `cache-eviction-policy` if single entries should leave by their use.
- See the path `objects-of-a-list-each-once` if objects of a list must be marked as seen, and nothing is kept for later.
- See the path `results-stored-in-a-full-cache` if each entry is a file on the disk.
- The generation and the counter must not wrap round: empty the cache before that, or old entries look valid.
- Not exactly the same result: within which entries stay: an answer is always right, but B drops as much as A, C and D keep more.
