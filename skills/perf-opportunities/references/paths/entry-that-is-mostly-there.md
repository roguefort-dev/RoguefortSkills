# Entry that is mostly there

Problem: Several threads ask a shared map for an entry and add it if it is missing; most of the time it is there.

Search words: thundering herd, get or insert, concurrent map

## Versions

- **A**: the new entry is made, the lock is taken, the key is found, and the new entry is thrown away
- **B** `haproxy-118`: the key is looked up without the lock first; only a miss makes an entry and takes the lock. Not if entries can be removed while others read.
- **C** `duckstation-244`: the lookup under the lock uses the borrowed text, and an entry is made only if the key is missing
- **D** `haproxy-118` + `duckstation-244`: a look without the lock; after a miss a second look under the lock before the entry is made. Not if entries can be removed while others read.

## Go straight to

- hits: 99% or more are there; use: calls spread over many keys: **B** (`haproxy-118`). Gain over A 2.9-4.7x, C 1.01-1.77x, D 0.85-1.24x. Slower than D in "all there, 8 threads" (compiled for plain x86-64).
  - If entries can be removed while others read: **C** (`duckstation-244`). Gain over A 1.93-3.5x.
- hits: all are there; use: half of the calls for one key: **B** (`haproxy-118`). Gain over A 3.7-11x, C 1.28-9.6x, D 0.83-1.26x. Slower than D in "all there, half for one key, 4 threads" (compiled with AVX-512).
  - If entries can be removed while others read: **C** (`duckstation-244`). Gain over A 0.82-3.0x. Slower than A in "all there, half for one key, 8 threads" (compiled for plain x86-64).
- hits: half are there: **B** (`haproxy-118`). Gain over A 1.42-1.87x, C 1.08-2.1x, D 1.00-1.64x.
  - If entries can be removed while others read:
    - Compiled for plain x86-64: **A**. Gain over C 0.78-1.25x. Slower than C in "half there, 1 threads" (compiled for plain x86-64).
    - Compiled with AVX-512 allowed: **C** (`duckstation-244`). Gain over A 0.90-1.42x.
- Anything else: **C** (`duckstation-244`), the best over all measured cases without special needs. Gain over A 0.80-3.5x. Slower than A in "half there, 8 threads" (compiled for plain x86-64).

## Notes

- The look without the lock needs links that are written with release and read with acquire order.
- After a miss, B and D look again under the lock, because another thread may have added the key.
- C can be slower than A when many threads want one key, because nearly all its work lies inside the lock.
