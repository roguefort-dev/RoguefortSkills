# New buffers for the emptied slots of a ring

Problem: A receiver takes bursts of items out of a ring that a device fills, and must put a new buffer from a pool into each emptied slot.

Search words: refill, replenish, rx ring, bulk allocation, mempool

## Versions

- **A**: for each item at once: one buffer from the pool, into the slot, and the position is moved
- **B** `jemalloc-021`: the same, but from a list of the thread that is filled with 64 buffers in one call
- **C** `dpdk-027`: all emptied slots at the end of the receive call, with one call of the pool and one move of the position
- **D**: the same, but after the user has read the items and given their buffers back
- **E** `dpdk-027`: at the end of the call, but only when 64 slots or more are empty. Not if the ring is so short that 64 or more empty slots would lose items.
- **F**: 256 slots or more at the start of a call. Not if the ring is so short that 64 or more empty slots would lose items.

## Go straight to

- size: bursts of about 4 items: **E** (`dpdk-027`). Gain over A 1.13-1.38x, B 1.10-1.23x, C 1.19-1.37x, D 1.15-1.48x, F 0.98-1.07x.
  - If the ring is so short that 64 or more empty slots would lose items:
    - Compiled for plain x86-64: **A**. Gain over B 0.87-1.06x, C 0.95-1.06x, D 0.98-1.18x. Slower than B in "ring of 512, bursts of 4, 64 bytes read, pool of the thread" (compiled for plain x86-64).
    - Compiled with AVX-512 allowed: **B** (`jemalloc-021`). Gain over A 1.06-1.14x, C 1.11-1.19x, D 1.07-1.19x.
- size: bursts of about 32 items: **C** (`dpdk-027`). Gain over A 1.06-1.24x, B 1.01-1.08x, D 0.97-1.04x, E 0.94-0.99x, F 0.96-1.00x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `objects-kept-back-by-each-thread` if several threads take buffers from the pool.
- Here nobody read the position. With a real device each move is also a write over the bus, which speaks for one move for many slots.
- If the pool has too few buffers, leave the slots empty and count them again at the next call. The pool never ran out here.
- Not exactly the same result: within which buffer a slot gets and how long it stays empty; the items are the same.
