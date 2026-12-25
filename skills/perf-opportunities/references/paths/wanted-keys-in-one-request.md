# Wanted keys in one request

Problem: Answer a request for several keys: return those found in a cache, make values for the absent ones, and count hits and misses.

Search words: multi get, lock

## Versions

- **A**: a map of the found ones and a second one for the results; for each absent key a closure and three small objects on the heap; an atomic addition for each hit and each miss
- **B** `kafka-080`: the same, but one object receives the three results of an absent key
- **C** `netty-056`: the same as A, but the closure is made once before the loop
- **D** `kafka-080` + `netty-100`: the same as A, but the closure and its results lie on the stack
- **E** `rocksdb-172`: the same as A, but hits and misses are counted in a local variable and added once at the end
- **F** `h2o-055`: one map with the wanted keys; the values are written into it, and there is no second map. Not if a key can stand twice in one request.
- **G** `h2o-055` + `rocksdb-172` + `kafka-080`: the same map is kept and used again for the next request; hits and misses are counted in a local variable, and nothing goes to the heap. Not if a key can stand twice in one request.

## Go straight to

- size: 4 to 1,000 keys in a request; hits: all are in the cache: **G** (`h2o-055` + `rocksdb-172` + `kafka-080`). Gain over A 3.1-4.1x, B 3.1-4.1x, C 3.1-4.4x, D 3.1-4.1x, E 3.0-4.0x, F 1.87-2.4x.
  - If a key can stand twice in one request: **A**. Gain over B 0.98-1.01x, C 1.01-1.21x, D 1.00x, E 0.96-0.98x.
- size: 4 keys in a request; hits: 1 in 10 is absent: **G** (`h2o-055` + `rocksdb-172` + `kafka-080`). Gain over A 3.4-3.6x, B 3.1-3.4x, C 3.5-3.7x, D 2.9-3.2x, E 3.3-3.5x, F 2.4x.
  - If a key can stand twice in one request: **B** (`kafka-080`). Gain over A 1.07-1.09x, C 1.11-1.14x, D 0.93-0.94x, E 1.04-1.07x.
- size: 32 to 1,000 keys in a request; hits: 1 in 10 is absent: **G** (`h2o-055` + `rocksdb-172` + `kafka-080`). Gain over A 2.9-3.6x, B 2.6-3.3x, C 2.3-3.1x, D 2.3-3.0x, E 2.8-3.5x, F 2.2-2.6x.
  - If a key can stand twice in one request: **C** (`netty-056`). Gain over A 1.16-1.25x, B 1.07-1.12x, D 0.96-0.99x, E 1.13-1.23x.
- size: 4 to 1,000 keys in a request (fewest per 1000 keys): **G** (`h2o-055` + `rocksdb-172` + `kafka-080`).
  - If a key can stand twice in one request: **D** (`kafka-080` + `netty-100`). Gain over A 1.00-22x, B 1.00-11x, C 1.10-1.55x, E 1.00-22x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Most of the gain is the map: F took 1.3 to 2.1 times less time than A, B to E at most 1.3 times less.
- F and G see a key that stands twice only once, so their counts of hits and misses differ from those of A.
- One thread; with several the additions to the shared numbers cost more. The boxes stand for objects of a language with a collector, where one costs less: look at the count of allocations.
