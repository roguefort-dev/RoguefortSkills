# Items that arrive at the front

Problem: Build a list whose new items mostly go to its front, then read it in order.

Search words: prepend, linked list, deque

## Versions

- **A**: one array with its free room at the end; an item for the front moves all others
- **B** `v8-136`: one array with its free room in front; an item for the end moves all others while there is room in front
- **C** `haproxy-014`: two lists that both grow at the end; the one for the front is read backwards. Needs a storage order of its own.
- **D** `dolphin-041`: a ring that doubles when it is full. Needs a storage order of its own.
- **E**: one array with free room on both sides

## Go straight to

- size: up to about 60 items; shape: all arrive at the front: **B** (`v8-136`). Gain over A 1.29-2.4x, C 1.06-1.14x, D 1.16-1.20x, E 0.99-1.10x.
- size: about 5 items; shape: some arrive at the end: **E**. Gain over A 1.45-1.87x, B 1.18-1.71x, C 1.29-1.67x, D 1.38-1.90x.
- size: about 60 items; shape: some arrive at the end: **E**. Gain over A 1.17-1.65x, B 0.94-1.81x, C 1.01-1.32x, D 0.88-1.11x. Slower than D in "60 items, 1 in 10 at the end" (compiled for plain x86-64).
- size: thousands of items; shape: all arrive at the front: **B** (`v8-136`). Gain over A 65x, C 0.91-1.37x, D 1.00-1.02x, E 1.11-1.72x.
- size: thousands of items; shape: some arrive at the end: **D** (`dolphin-041`). Gain over A 18-53x, B 3.8-53x, C 0.86-1.33x, E 0.89-1.51x. Slower than C in "60,000 items, half at the end" (compiled with AVX-512), E in "3,000 items, half at the end" (compiled for plain x86-64).
  - If the storage order is given: **E**. Gain over A 18-52x, B 3.7-40x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 1.16-59x.

## Notes

- A, B and E keep the items in one piece of memory. C and D give the reader two pieces.
