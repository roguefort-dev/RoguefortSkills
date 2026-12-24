# Queue used at both ends

Problem: Elements of 8 to 64 bytes are added at the end of a queue and taken from its front, sometimes also from its end.

## Versions

- **A**: a plain list; taking the first element moves all others
- **B** `abseil-096`: linked blocks of 64 elements; an empty block is freed at once
- **C** `abseil-096` + `netty-061`: the same blocks, one empty block is kept
- **D** `abseil-096` + `netty-061`: blocks that grow up to a limit, one empty block is kept
- **E** `abseil-096` + `curl-065`: the same blocks of 64, up to 8 empty ones are kept
- **F**: a ring that grows (the deque of the library)
- **G** `dolphin-041`: a ring of a fixed size. Not if the largest length of the queue is not known.

## Go straight to

- size: up to about 4 elements: **G** (`dolphin-041`). Gain over A 1.76-3.0x, B 1.60-2.4x, C 1.45-1.92x, D 1.74-2.4x, E 1.37-1.93x, F 1.25-1.55x.
  - If the largest length of the queue is not known: **F**. Gain over A 1.38-1.97x, B 1.22-1.95x, C 1.10-1.53x, D 1.33-1.95x, E 1.04-1.54x.
- size: hundreds of elements or more: **G** (`dolphin-041`). Gain over A 6.4-259x, B 1.28-2.2x, C 1.20-2.0x, D 1.01-1.60x, E 1.12-1.92x, F 1.06-1.91x.
  - If the largest length of the queue is not known: **F**. Gain over A 5.6-211x, B 1.08-1.52x, C 1.07-1.29x, D 0.70-1.11x, E 1.00-1.30x. Slower than D in "8 bytes, filled with 2,000 and emptied" (compiled for plain x86-64).
- use: a stack that grows and shrinks by a few elements: **G** (`dolphin-041`). Gain over A 0.72-1.43x, B 2.8-6.5x, C 0.90-2.0x, D 0.88-2.1x, E 0.89-2.1x, F 0.82-1.46x. Slower than A in "64 bytes, stack at the border of a block" (compiled with AVX-512), D in "64 bytes, stack at the border of a block" (compiled with AVX-512), E in "64 bytes, stack at the border of a block" (compiled with AVX-512), F in "64 bytes, stack at the border of a block" (compiled with AVX-512).
  - If the largest length of the queue is not known: **A**. Gain over B 3.3-4.5x, C 0.92-1.40x, D 1.04-1.49x, E 1.18-1.89x, F 0.89-1.16x. Slower than F in "8 bytes, stack at the border of a block" (compiled for plain x86-64).
- Anything else: **F**, the best over all measured cases without special needs.

## Notes

- See the path `queue-of-waiting-pointers` if the queue holds pointers, or there are thousands of queues.
- Without a spare block (B) a length that moves over the border of a block allocates and frees each time.
