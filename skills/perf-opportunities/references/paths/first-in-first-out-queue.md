# First in first out queue

Problem: Elements of 8 to 64 bytes are added at the end of a queue and taken from its front, sometimes also from its end.

Search words: deque, circular buffer, linked list, chunked

## Versions

- **A**: a plain list; taking the first element moves all others
- **B**: a linked list with a block of memory for each item
- **C**: a linked list of blocks with 7 elements each (for pointers one cache line with the link)
- **D** `curl-065`: the same blocks of 7, up to 4 empty ones are kept for later
- **E** `abseil-096`: linked blocks, each twice as large as the last, up to 256 elements
- **F** `abseil-096`: linked blocks that double, with a count that stops the queue at a limit. Not if the largest length of the queue is not known.
- **G** `abseil-096`: linked blocks of 64 elements; an empty block is freed at once. Takes more memory.
- **H** `abseil-096` + `netty-061`: the same blocks of 64, one empty block is kept. Takes more memory.
- **I** `abseil-096` + `netty-061`: blocks that grow up to 1,024 elements, one empty block is kept
- **J** `abseil-096` + `curl-065`: the same blocks of 64, up to 8 empty ones are kept. Takes more memory.
- **K**: a ring that doubles when it is full (the deque of the library)
- **L** `dolphin-041`: a ring of a fixed size. Not if the largest length of the queue is not known. Takes more memory.

## Go straight to

- use: one queue, taken only from the front; size: up to about 50,000 elements: **L** (`dolphin-041`). Gain over A 1.82-301x, B 5.2-44x, C 1.99-8.8x, D 1.37-8.5x, E 1.19-3.8x, F 1.33-6.5x, G 1.33-4.4x, H 0.67-2.9x, I 1.04-2.4x, J 0.97-3.3x, K 0.98-2.0x. Slower than H in "8 bytes, one queue, 3 to 4 items" (compiled with AVX-512).
  - If the largest length of the queue is not known: **K**. Gain over A 1.34-192x, B 5.3-27x, C 1.88-5.2x, D 0.89-4.6x, E 0.89-2.8x, G 1.10-2.8x, H 0.51-1.70x, I 0.80-1.60x, J 0.75-1.82x. Slower than D in "64 bytes, one queue, bursts of 20" (compiled with AVX-512), E in "8 bytes, one queue, bursts of 1000" (compiled with AVX-512), H in "8 bytes, one queue, 3 to 4 items" (compiled with AVX-512), I in "8 bytes, one queue, 3 to 4 items" (compiled with AVX-512), J in "8 bytes, one queue, 3 to 4 items" (compiled with AVX-512).
- use: one queue, taken only from the front; size: one burst of about a million elements: **L** (`dolphin-041`). Gain over B 8.0-30x, C 2.5-6.9x, D 2.3-6.9x, E 1.29-2.3x, F 1.17-1.86x, G 1.62-3.4x, H 1.56-3.0x, I 1.58-2.1x, J 2.4-2.9x, K 1.90-2.1x.
  - If the largest length of the queue is not known: **E** (`abseil-096`). Gain over B 5.4-14x, C 1.62-3.1x, D 1.62-3.3x, G 1.05-1.50x, H 1.08-1.42x, I 0.92-1.31x, J 1.30-1.83x, K 0.84-1.55x. Slower than K in "8 bytes, one queue, a burst of 1 million" (compiled with AVX-512).
- use: a stack that grows and shrinks by a few elements: **A**. Gain over G 3.1-4.2x, H 0.90-1.91x, I 0.90-1.56x, J 1.06-1.77x, K 0.84-1.11x, L 0.79-1.18x. Slower than I in "64 bytes, one queue, stack at the border of a block" (compiled with AVX-512), K in "64 bytes, one queue, stack at the border of a block" (compiled with AVX-512), L in "64 bytes, one queue, stack at the border of a block" (compiled with AVX-512).
- use: thousands of short queues, speed counts: **L** (`dolphin-041`). Gain over A 1.72-2.6x, B 4.0-12x, C 2.3-3.5x, D 1.19-2.2x, E 1.97-3.6x, F 2.8-4.4x, G 1.00-1.27x, H 0.92-1.50x, I 2.1-3.6x, J 1.11-1.36x, K 1.29-1.81x.
  - If the largest length of the queue is not known: **G** (`abseil-096`). Gain over A 1.38-2.4x, B 3.2-9.6x, C 1.84-3.3x, D 1.04-2.0x, E 1.58-2.9x, H 0.90-1.46x, I 1.79-3.6x, J 0.91-1.33x, K 1.09-1.76x. Slower than H in "64 bytes, 20,000 queues of 0 to 20 items, a push or a pop" (compiled for plain x86-64).
    - If memory is tight: **K**. Gain over A 1.27-1.43x, B 3.0-6.7x, C 1.70-1.91x, D 0.92-1.21x, E 1.45-2.0x, I 1.64-2.0x.
- use: thousands of short queues, memory counts; size: elements of 8 bytes (fewest bytes): **A**. Gain over B 1.20x, C 1.38x, D 1.52x, E 2.2x, F 2.8x, G 8.0x, H 8.0x, I 2.7x, J 8.0x, K 1.10x, L 3.8x.
- use: thousands of short queues, memory counts; size: elements of 64 bytes (fewest bytes): **B**. Gain over A 1.41x, C 1.97x, D 2.2x, E 2.2x, F 2.9x, G 17x, H 17x, I 3.0x, J 17x, K 1.44x, L 8.2x.
- Anything else: **K**, the best over all measured cases without special needs. Gain over A 0.90-192x. Slower than A in "8 bytes, one queue, stack at the border of a block" (compiled for plain x86-64).

## Notes

- See the path `queue-between-two-threads` if one thread adds and another one takes.
- See the path `take-from-front-of-buffer` if bytes wait and each write takes some of them.
- See the path `queue-with-holes-at-its-end` if items also leave from the middle.
- See the path `many-queues-that-are-mostly-empty` if there are many queues that share one stock of blocks.
- A ring that doubles copies all items at that moment; linked blocks never move an item.
- The versions with links in one direction (B, C, D, E, F) cannot take from the end and were not measured as a stack.
- At the limit, F and L must refuse the element or let the sender wait. Without this test a ring writes over elements that still wait.
- Without a spare block (G) a length that moves over the border of a block allocates and frees each time.
- Blocks of 64 (G, H, J) take far more memory than the others only if the queues are short; so does a fixed ring (L) that is much larger than its usual content.
