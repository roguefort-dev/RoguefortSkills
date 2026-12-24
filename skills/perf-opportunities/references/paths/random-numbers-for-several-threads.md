# Random numbers for several threads

Problem: Several threads take random numbers that need not be secret.

## Versions

- **A**: one generator behind a lock
- **B** `dolphin-297`: one generator behind a spin lock
- **C** `folly-012`: one common atomic counter, each value hashed
- **D** `folly-132`: 16 generators behind spin locks, chosen by the thread
- **E** `haproxy-132`: a generator in thread-local memory
- **F** `haproxy-132`: a generator in a variable that is passed to the code of the thread. Not if the state cannot be handed down to the code that draws.

## Go straight to

- threads: 1: **E** (`haproxy-132`). Gain over A 1.00-5.3x, B 1.00-2.6x, C 1.00-3.1x, D 0.98-2.7x, F 0.98-1.08x.
- threads: 2 or more; rate: one number after the other: **E** (`haproxy-132`). Gain over A 13-215x, B 15-452x, C 2.5-54x, D 1.49-2.6x, F 0.54-1.77x. Slower than F in "4 threads, one number after the other" (compiled for plain x86-64).
- threads: 2 or more; rate: about 100 ns of other work between two numbers: **D** (`folly-132`). Gain over A 1.89-17x, B 0.98-11x, C 1.02-1.70x, E 0.98-1.11x, F 0.97-1.02x.
- Anything else: **E** (`haproxy-132`), the best over all measured cases without special needs.

## Notes

- See the path `random-entry-of-a-table` if the numbers choose entries of a table.
- Not exactly the same result: within the numbers themselves: each version gives another sequence of the same quality.
