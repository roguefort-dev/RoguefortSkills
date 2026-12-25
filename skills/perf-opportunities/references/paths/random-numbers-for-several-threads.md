# Random numbers for several threads

Problem: Several threads take random numbers that need not be secret.

Search words: rng, thread-local, xorshift, seed, contention

## Versions

- **A**: one generator behind a lock
- **B** `dolphin-297`: one generator behind a spin lock
- **C** `folly-012`: one common atomic counter, each value hashed
- **D** `folly-132`: 16 generators behind spin locks, chosen by the thread
- **E** `haproxy-132`: a generator in thread-local memory
- **F** `haproxy-132`: a generator in a variable that is passed to the code of the thread. Not if the state cannot be handed down to the code that draws.

## Go straight to

- threads: 1: **E** (`haproxy-132`). Gain over A 1.00-5.3x, B 1.00-2.6x, C 1.00-3.1x, D 1.00-2.7x, F 1.00-1.08x.
- threads: 2 or more; rate: one number after the other: **E** (`haproxy-132`). Gain over A 63-967x, B 38-1664x, C 13-137x, D 2.1-2.7x, F 0.91-1.09x.
- threads: 2 or more; rate: about 100 ns of other work between two numbers: **D** (`folly-132`). Gain over A 2.1-18x, B 1.02-12x, C 1.07-2.7x, E 1.00-1.01x, F 1.00-1.03x.
- Anything else: **E** (`haproxy-132`), the best over all measured cases without special needs. Gain over A 1.00-967x.

## Notes

- See the path `random-entry-of-a-table` if the numbers choose entries of a table.
- Each thread had a core of its own and all ran at the same time; eight threads were spread over two dies.
- Give each generator and each lock a cache line of its own.
- Not exactly the same result: within the numbers themselves: each version gives another sequence of the same quality.
