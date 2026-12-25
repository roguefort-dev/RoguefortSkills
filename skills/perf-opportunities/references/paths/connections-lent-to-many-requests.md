# Connections lent to many requests

Problem: Lend a few connections to many requests; a request that finds none waits until one comes back.

Search words: connection pool, lock-free, semaphore

## Versions

- **A**: a list of idle connections and a queue of waiting requests behind one lock
- **B** `haproxy-124`: the same behind a spin lock that waits longer after each failed try
- **C** `mimalloc-018`: a stack of idle connections without a lock; the lock is only for requests that wait. Not if requests must be served in the order in which they came.
- **D** `mimalloc-018`: an array of atomic slots, searched from the place of the last success; who finds none pauses and looks again. Not if requests must be served in the order in which they came.

## Go straight to

- threads: one:
  - Compiled for plain x86-64: **A**. Gain over B 0.96-0.99x, C 0.84-0.99x, D 0.89-1.01x. Slower than C in "1 threads, two connections for each, used for about 15 ns" (compiled for plain x86-64), D in "1 threads, two connections for each, used for about 15 ns" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **B** (`haproxy-124`). Gain over A 0.99-1.27x, C 1.00-1.16x, D 1.01-1.17x.
- threads: 4 to 8; use: a connection is held for a moment only (about 15 ns): **D** (`mimalloc-018`). Gain over A 5.2-58x, B 3.0-21x, C 3.8-133x.
  - If requests must be served in the order in which they came: **B** (`haproxy-124`). Gain over A 0.53-5.0x. Slower than A in "4 threads, half as many connections, used for about 15 ns" (compiled with AVX-512).
- threads: 4 to 8; use: a connection is held for about 200 ns or longer: **D** (`mimalloc-018`). Gain over A 1.15-13x, B 1.99-8.4x, C 1.04-12x.
  - If requests must be served in the order in which they came: **A**. Gain over B 0.47-3.1x. Slower than B in "8 threads, two connections for each, used for about 200 ns" (compiled with AVX-512).
- Anything else: **B** (`haproxy-124`), the best over all measured cases without special needs. Gain over A 0.33-5.0x. Slower than A in "4 threads, two connections for each, used for about 200 ns" (compiled with AVX-512).

## Notes

- See the path `buffers-borrowed-by-several-threads` if a new item can be made when none is left, so that nobody waits.
- C and D: a request that comes late can overtake one that waits; in D it can happen again and again.
- D keeps waiting requests busy with looking: for waits of milliseconds let them sleep in a queue.
- C needs a counter beside the head of the stack, or an item that went out and came back breaks the list.
- Not exactly the same result: within the order in which waiting requests get a connection.
