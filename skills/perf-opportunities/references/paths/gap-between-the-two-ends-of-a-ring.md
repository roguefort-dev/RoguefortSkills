# Gap between the two ends of a ring

Problem: A ring has a pair of positions for its senders and one for its receivers (claimed, announced), and threads on both sides write them; how far apart do the pairs lie?

Search words: false sharing, cache line, padding, mpmc, spsc

## Versions

- **A**: both pairs in one cache line
- **B** `jemalloc-037`: each pair at the start of a cache line of its own, 64 bytes apart
- **C** `jemalloc-037`: an empty line between the pairs, 128 bytes apart
- **D**: two empty lines between the pairs
- **E** `aeron-066`: 128 bytes apart, and each side keeps the last position that it saw of the other and reads the shared one only when that is used up. Not if several threads send or receive.

## Go straight to

- threads: one sender, one receiver; rate: without a pause; size: groups of 1 to 8 items: **E** (`aeron-066`). Gain over A 1.99-2.2x, B 1.98-2.9x, C 1.96-2.6x, D 1.90-2.7x.
  - If several threads send or receive: **A**. Gain over B 0.95-1.37x, C 0.91-1.25x, D 0.91-1.27x.
- threads: one sender, one receiver; rate: without a pause; size: groups of 32 items:
  - Compiled for plain x86-64: **E** (`aeron-066`). Gain over A 1.52x, B 1.65x, C 1.66x, D 1.65x.
    - If several threads send or receive: **A**. Gain over B 1.09x, C 1.09x, D 1.09x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.11x, C 0.97x, D 1.17x, E 1.13x.
- threads: one sender, one receiver; rate: about 100 ns of work between two groups: **A**. Gain over B 1.00-1.01x, C 1.00-1.02x, D 1.00-1.02x, E 0.89-1.01x. Slower than E in "1 sender, 1 receiver, groups of 1, work between" (compiled with AVX-512).
- threads: three senders, three receivers: **A**. Gain over B 1.60-3.3x, C 1.58-3.1x, D 1.59-3.2x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `locks-side-by-side` if each thread uses only its own entry.
- See the path `counter-with-one-writer` if the question is with which instructions the only sender claims and announces a position.
- See the path `ring-beside-words-of-another-thread` if the slots of the ring, not its positions, lie beside words of other threads.
- See the path `queue-between-two-threads` if one sender and one receiver hand over single words, and the kind of ring is open.
- See the path `queue-with-threads-on-both-sides` if the question is how several threads claim places.
- One line for both pairs wins here because each thread needs the pairs of both sides at every step: one line moves instead of two. Positions or counters that only one thread uses belong into lines of their own.
- Six cores of a Ryzen 9 7900X that share their last cache; the threads did little else. Other data beside the positions was not tested, nor processors that fetch lines in pairs, for which C is meant.
