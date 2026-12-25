# Room behind the slowest reader

Problem: The sender of a ring waits until every reader has passed the place it wants to write.

Search words: disruptor, sequence, cache line, cached minimum, ring buffer

## Versions

- **A**: for each item the sender reads the positions of all readers and takes the smallest
- **B** `folly-114`: the same with relaxed loads and one fence after them
- **C** `aeron-066`: the sender remembers the smallest position it has seen, and reads all positions again only when that limit is reached
- **D** `disruptor-001`: the readers follow each other, so the sender reads only the position of the last one, for each item. Not if the readers do not wait for each other.
- **E** `disruptor-001` + `aeron-066`: the position of the last reader is remembered as in C. Not if the readers do not wait for each other.

## Go straight to

- use: quick readers that do not wait for each other: **C** (`aeron-066`). Gain over A 1.08-4.9x, B 1.07-5.0x.
- use: quick readers that follow each other; size: a ring of 8 or 64 places: **D** (`disruptor-001`). Gain over A 1.12-3.8x, B 1.11-3.8x, C 1.06-1.25x, E 0.94-1.05x.
  - If the readers do not wait for each other: **C** (`aeron-066`). Gain over A 1.00-3.4x, B 0.99-3.3x.
- use: quick readers that follow each other; size: a ring of 4,096 places: **C** (`aeron-066`). Gain over A 9.4-15x, B 9.2-15x, D 1.07-1.34x, E 0.94-1.02x.
- use: the last reader is much slower than the sender: **A**. Gain over B 0.96-1.03x, C 0.94-1.15x, D 0.80-1.09x, E 0.81-1.07x. Slower than D in "8 places, 7 readers in a chain, the last one slow" (compiled for plain x86-64), E in "8 places, 7 readers in a chain, the last one slow" (compiled for plain x86-64). The sender waits for the reader most of the time, so there is nothing to gain.
- Anything else: **C** (`aeron-066`), the best over all measured cases without special needs. Gain over A 0.87-15x. Slower than A in "64 places, 7 readers in a chain, the last one slow" (compiled for plain x86-64).

## Notes

- See the path `stages-that-wait-for-the-one-before` if a stage in the middle of the chain waits, not the sender.
- On x86-64 A and B are the same instructions; B can only help on processors with weaker ordering.
- The remembered limit is never larger than the real one, so it is safe. A new reader must start at a place that the sender has not yet passed.
- Every thread had a core of its own; with 7 readers they lay on two groups of cores.
