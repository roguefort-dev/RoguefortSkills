# Counters that decay

Problem: Count events in a large table where every counter loses half of its value in each time window.

Search words: limiter, saturating, clock, half-life

## Versions

- **A**: a timer goes over the table and halves every counter
- **B** `scylladb-027`: the counter holds the number of its last window in its low 8 bits and is shifted when it is used; each window also renews a small part of the table
- **C** `scylladb-027`: the same with the window number in a second array
- **D**: counters are floats; what is added doubles with each window, and all are scaled down after 100 windows
- **E** `caffeine-039`: 16 counters of 4 bits in a word; a timer halves a word with one shift and one mask. Not if counts above 15 must be told apart.
- **F** `caffeine-022`: after every few additions the next few counters are halved; there is no timer

## Go straight to

- size: about 4,000 counters; use: the time of an addition counts: **A**. Gain over B 1.18-2.0x, C 0.97-1.64x, D 0.79-1.34x, E 1.22-2.0x, F 0.97-1.28x. Slower than D in "4096 counters, a window for 512 additions" (compiled for plain x86-64).
- size: a million counters or more; use: the time of an addition counts: **E** (`caffeine-039`). Gain over A 1.16-1.94x, B 2.5-4.6x, C 2.1-3.2x, D 1.28-2.6x, F 1.38-2.6x.
  - If counts above 15 must be told apart: **A**. Gain over B 1.75-2.5x, C 1.38-2.0x, D 1.03-1.37x, F 1.02-1.38x.
- size: a million counters or more; use: the longest pause counts: **B** (`scylladb-027`). Gain over A 27-80x, C 1.00-1.36x, D 23-70x, E 3.9-19x. F has no such pause at all.
- Anything else: **C** (`scylladb-027`), the best over all measured cases without special needs. Gain over A 0.49-80x. Slower than A in "1048576 counters, a window for 131072 additions" (compiled with AVX-512).

## Notes

- See the path `use-counts-in-little-memory` if keys have no counter of their own and a rough answer is enough.
- B and C: with 8 bits for the window number, every counter must be renewed before 256 windows have passed, or an old one looks new.
- B has 8 bits less for the count and falls back to 0 above that. E stops at 15, so a busy counter also reaches 0 sooner.
- D: a 32-bit float no longer grows by one above about 16 million, and the doubled steps leave its range if counts are much larger than that.
- In F the halving follows the number of additions and not the clock: without events nothing decays.
- Not exactly the same result: within a value of 2 for D; E stops at 15; F halves the counters at different moments of the window.
