# Add to several locked targets

Problem: Several threads each hold work for several targets, and each target has its own lock; every piece of work goes into its target once.

Search words: mutex, try lock, deadlock, contention

## Versions

- **A**: a list of open targets; a busy one (try-lock fails) goes back to the end of the list, round and round until the list is empty
- **B**: the same, but the thread yields after each try that fails
- **C** `memcached-093`: waits for the lock of each target, all threads in the same order
- **D** `memcached-093`: waits for the lock of each target, each thread in a random order
- **E** `clickhouse-089`: one try-lock for each target; the busy ones are kept and waited for afterwards, one after the other

## Go straight to

- use: only the time until all is done counts, and there is a free core for each thread: **A**. Gain over B 0.96-1.48x, C 0.97-3.0x, D 1.09-2.9x, E 1.01-2.2x.
- use: processor time counts too; size: a lock is held for about 20 us or less:
  - Compiled for plain x86-64: **A**. Gain over B 0.98-1.60x, C 0.98-1.32x, D 1.06-1.88x, E 1.09-1.45x.
  - Compiled with AVX-512 allowed: **E** (`clickhouse-089`). Gain over A 0.82-1.79x, B 0.64-2.2x, C 0.95-1.49x, D 1.15-2.4x. Slower than A in "20 us under the lock, 50 us outside, processor" (compiled with AVX-512), B in "20 us under the lock, 50 us outside, processor" (compiled with AVX-512).
- use: processor time counts too; size: a lock is held for 200 us or more, by these threads or by another one: **E** (`clickhouse-089`). Gain over A 1.52-23x, B 1.86-22x, C 0.85-2.0x, D 0.87-1.71x. Slower than C in "20 us under the lock, 50 us outside, another thread holds one for 1000 us, processor" (compiled for plain x86-64), D in "2 us under the lock, 5 us outside, another thread holds one for 200 us, processor" (compiled for plain x86-64).
- Anything else: **E** (`clickhouse-089`), the best over all measured cases without special needs. Gain over A 0.47-23x. Slower than A in "2 us under the lock, 5 us outside, another thread holds one for 200 us, wall" (compiled for plain x86-64).

## Notes

- No version holds two locks at a time, so no order of visits can lead to a deadlock.
- With more threads than cores, going round (A, B) can take the core from the thread that holds the lock: wait for the lock then.
- Pieces of work whose result depends on their order (sums of real numbers, lists) come out a little different from run to run in every version.
- Not exactly the same result: within the order in which the targets get the work of the threads: the order in which a thread visits them differs.
