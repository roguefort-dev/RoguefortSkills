# Queue of waiting pointers

Problem: A first-in first-out queue of pointers.

## Versions

- **A**: a linked list with a block of memory for each item
- **B**: a linked list of blocks with 7 pointers each
- **C** `curl-065`: the same blocks, up to 4 empty ones are kept for later
- **D** `abseil-096`: linked blocks, each twice as large as the last
- **E** `abseil-096`: the same, with a count that stops the queue at a limit. Not if the largest length of the queue is not known.
- **F**: a ring that doubles when it is full
- **G** `dolphin-041`: a ring of a fixed size. Not if the largest length of the queue is not known.

## Go straight to

- use: one queue of any length, speed counts: **G** (`dolphin-041`). Gain over A 19-45x, B 3.7-9.5x, C 1.57-9.5x, D 1.66-3.9x, E 1.99-5.7x, F 1.31-4.5x.
  - If the largest length of the queue is not known: **F**. Gain over A 9.9-24x, B 2.1-4.3x, C 1.05-4.1x, D 0.86-1.61x. Slower than D in "a burst of 1 million" (compiled with AVX-512).
- use: thousands of short queues, speed counts: **G** (`dolphin-041`). Gain over A 8.5-8.7x, B 3.3-3.4x, C 2.1x, D 3.7x, E 4.0x, F 1.76-1.80x.
  - If the largest length of the queue is not known: **F**. Gain over A 4.7-5.0x, B 1.85-1.94x, C 1.14-1.18x, D 2.0-2.1x.
- use: thousands of short queues, memory counts (fewest bytes): **F**. Gain over A 1.09x, B 1.26x, C 1.38x, D 2.0x, E 2.6x, G 3.4x.
- Anything else: **F**, the best over all measured cases without special needs.

## Notes

- See the path `queue-used-at-both-ends` if elements are also taken from the end or are larger than a pointer.
- A ring that doubles copies all items at that moment; linked blocks never move an item.
