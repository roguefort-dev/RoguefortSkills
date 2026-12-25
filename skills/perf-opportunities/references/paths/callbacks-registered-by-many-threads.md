# Callbacks registered by many threads

Problem: Threads register a callback at a common source and remove it soon after; the source can call them all.

Search words: observer, sharded, listener, subscribe, per-cpu

## Versions

- **A**: one list behind one lock, a new node for each registration
- **B**: one list behind one lock, removed nodes are used again
- **C** `jemalloc-096`: one list; free nodes lie in stripes with locks of their own
- **D** `folly-132`: a list, its lock and its free nodes for each stripe; the number of the processor chooses the stripe. Not if callbacks must be called in one fixed order, or all under one lock.
- **E** `folly-132`: the same, the number of the thread chooses the stripe. Not if callbacks must be called in one fixed order, or all under one lock.

## Go straight to

- threads: 1: **B**. Gain over A 3.7-4.0x, C 1.61-1.66x, D 1.14-1.28x, E 1.09-1.14x.
- threads: 2 to 8:
  - Compiled for plain x86-64: **E** (`folly-132`). Gain over A 12-108x, B 7.5-77x, C 7.7-88x, D 0.85-2.1x. Slower than D in "2 threads, 32 at a time each" (compiled for plain x86-64).
    - If callbacks must be called in one fixed order, or all under one lock: **B**. Gain over A 1.33-2.1x, C 0.61-1.47x. Slower than C in "2 threads, 1 at a time each" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **D** (`folly-132`). Gain over A 15-111x, B 7.7-80x, C 10-77x, E 0.90-1.96x. Slower than E in "4 threads, 1 at a time each" (compiled with AVX-512).
    - If callbacks must be called in one fixed order, or all under one lock: **B**. Gain over A 1.25-2.1x, C 0.97-1.83x.
- use: all callbacks are called far more often than one is registered: **C** (`jemalloc-096`). Gain over A 1.08-1.15x, B 1.08x, D 1.15-1.23x, E 1.46-1.54x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.00-4.0x.

## Notes

- If nodes are used again, the handle needs a number that changes, or an old handle removes a new registration.
- Call the callbacks outside the lock if one of them may register or remove.
- Not exactly the same result: within the order in which the callbacks are called.
