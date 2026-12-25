# Buffers shared out among memories

Problem: Place the buffers of a program into a small fast memory, a middle one and a large slow one.

Search words: delay line, sram, dma, scratchpad

## Versions

- **A**: all buffers in the large slow memory
- **B**: each request goes to the fastest memory that still has room
- **C** `faust-088`: the same, but each memory has a largest size that it accepts and a reserve that stays free
- **D**: all requests sorted by size, the smallest first into the fastest memory. Not if the buffers are asked for one by one.
- **E** `harfbuzz-070`: all requests sorted by accesses for each byte, the highest first into the fastest memory. Not if the buffers are asked for one by one.

## Go straight to

- use: accesses to the slow memory cost the most (lowest share): **E** (`harfbuzz-070`). Gain over A 12-125x, B 1.21-4.8x, C 1.32-2.2x, D 1.03x. Counted for random programs, no time was measured.
  - If the buffers are asked for one by one: **C** (`faust-088`). Gain over A 9.1-57x, B 0.55-2.4x. Slower than B in "accesses outside, few delay lines, delay lines last" (compiled for plain x86-64).
- use: accesses that miss the fast memory cost the most (lowest share): **E** (`harfbuzz-070`). Gain over A 4.7-20x, B 1.20-6.0x, C 1.37-1.84x, D 1.03-1.06x. Counted as well.
  - If the buffers are asked for one by one: **C** (`faust-088`). Gain over A 3.5-11x, B 0.88-3.3x. Slower than B in "accesses that miss the fast memory, many delay lines, delay lines last" (compiled for plain x86-64).

## Notes

- The numbers are the share of accesses that go to a slower memory; the lowest one is the best.
- Not exactly the same result: within the placement: every buffer finds room, but in another memory.
