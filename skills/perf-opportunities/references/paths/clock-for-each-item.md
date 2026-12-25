# Clock for each item

Problem: Compare the time limits of many items with the present time.

Search words: timeout, deadline, coarse clock, gettimeofday, expire

## Versions

- **A**: the system clock is read for each item
- **B**: the steady clock of the library is read for each item
- **C** `aeron-084`: the coarse clock of the system is read for each item. Not if a time that is some milliseconds late is not good enough.
- **D** `abseil-028`: the cycle counter is read for each item and turned into a time with a rate; now and then it is set by the system clock
- **E** `netty-020`: the system clock is read once for each batch. Not if the time must not be older than the item, because handling a batch takes long.
- **F** `netty-020` + `aeron-084`: the coarse clock is read once for each batch. Not if a time that is some milliseconds late is not good enough. Not if the time must not be older than the item, because handling a batch takes long.
- **G** `netty-020` + `abseil-028`: the cycle counter is read once for each batch. Not if the time must not be older than the item, because handling a batch takes long.

## Go straight to

- size: one item at a time: **C** (`aeron-084`). Gain over A 4.3-4.8x, B 5.4-6.0x, D 1.35-1.53x, E 4.4-5.2x, F 1.00-1.36x, G 1.39-1.55x.
  - If a time that is some milliseconds late is not good enough: **D** (`abseil-028`). Gain over A 3.1-3.2x, B 3.9-4.0x, E 3.2-3.4x, G 1.00-1.09x.
- size: batches of about 8 items:
  - Compiled for plain x86-64: **F** (`netty-020` + `aeron-084`). Gain over A 7.3-22x, B 9.0-27x, C 1.67-4.6x, D 2.2-7.0x, E 1.72-3.2x, G 1.02-1.18x.
    - If a time that is some milliseconds late is not good enough: **G** (`netty-020` + `abseil-028`). Gain over A 6.1-22x, B 7.6-27x, D 1.90-6.9x, E 1.45-3.1x.
      - If the time must not be older than the item, because handling a batch takes long: **D** (`abseil-028`). Gain over A 3.1-3.2x, B 3.9-4.0x.
  - Compiled with AVX-512 allowed: **G** (`netty-020` + `abseil-028`). Gain over A 6.2-22x, B 7.7-27x, C 1.43-4.6x, D 1.93-7.0x, E 1.47-3.2x, F 0.89-1.00x. Slower than F in "batches of 8, 30 ns of work" (compiled with AVX-512).
    - If the time must not be older than the item, because handling a batch takes long: **C** (`aeron-084`). Gain over A 4.4-4.8x, B 5.4-5.9x, D 1.34-1.53x.
      - If a time that is some milliseconds late is not good enough: **D** (`abseil-028`). Gain over A 3.1-3.2x, B 3.9-4.0x.
- size: batches of 64 items or more: **G** (`netty-020` + `abseil-028`). Gain over A 7.1-56x, B 8.8-69x, C 1.64-12x, D 2.2-18x, E 1.01-1.45x, F 0.90-1.05x.
  - If the time must not be older than the item, because handling a batch takes long: **C** (`aeron-084`). Gain over A 4.3-4.8x, B 5.3-6.0x, D 1.35-1.52x.
    - If a time that is some milliseconds late is not good enough: **D** (`abseil-028`). Gain over A 3.1-3.3x, B 3.9-4.2x.
- Anything else: **D** (`abseil-028`), the best over all measured cases without special needs. Gain over A 3.1-3.3x.

## Notes

- See the path `present-time-for-many-threads` if other threads need the time as well.
- See the path `one-reading-of-a-clock` if the question is which clock of Windows is read.
- See the path `wall-clock-asked-often` if each event needs a time of its own.
- See the path `long-times-from-short-stamps` if the items carry the low bits of a time.
- The cycle counter must run at a constant rate and equally on all cores; ask the processor for that.
- The step of the coarse clock depends on the system: about 1 to 16 ms.
- A system clock can be set back. For time spans use a steady one; most systems have a coarse form of it.
- The time of D and G can step back a little when it is set again by the system clock.
- Not exactly the same result: within the age and the step of the time.
