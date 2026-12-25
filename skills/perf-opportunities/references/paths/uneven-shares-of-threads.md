# Uneven shares of threads

Problem: Several threads work on a list whose items may differ widely in cost, and the slowest thread decides when all is done.

Search words: dynamic scheduling, guided, atomic counter, chunk size

## Versions

- **A** `eigen-122`: each thread gets one fixed share, the rest spread evenly
- **B** `kfr-049`: one thread does all of it
- **C**: all threads take the next item from one common counter
- **D**: as C, 16 items at a time
- **E**: as C, 256 items at a time
- **F** `highway-100`: each thread has a range with a counter of its own; when it is done it takes items from the ranges of the others
- **G** `highway-100`: as F, 16 items at a time
- **H** `highway-100`: as F, 256 items at a time
- **I**: each thread has a range; when it is done it takes the far half of the longest range that is left, item by item
- **J**: as I, the owner takes 16 items at a time
- **K** `ffmpeg-229`: a list in order of falling cost, given out item by item from one counter. Not if the cost of the items cannot be told before.
- **L** `ffmpeg-229`: the same, and the list has to be sorted first. Not if the cost of the items cannot be told before.

## Go straight to

- size: about 200 items; order: all cost about the same: **A** (`eigen-122`). Gain over B 1.71-3.7x, C 2.0-3.7x, D 1.07-1.29x, F 1.21-1.57x, G 1.07-1.43x, I 1.21-1.71x, J 1.07-1.43x, K 1.86-3.4x, L 2.5-6.3x.
- size: about 200 items; order: a few cost far more: **K** (`ffmpeg-229`). Gain over A 1.06-1.35x, B 1.63-1.71x, C 1.50-1.79x, D 1.11-1.41x, F 1.08-1.38x, G 1.08-1.35x, I 1.06-1.38x, J 1.03-1.38x, L 1.29-1.31x.
  - If the cost of the items cannot be told before: **A** (`eigen-122`). Gain over B 1.26-1.58x, C 1.33-1.47x, D 1.04-1.11x, F 1.00-1.03x, G 1.00-1.03x, I 1.00-1.07x, J 0.97-1.02x.
- size: about 200 items; order: the dear ones lie together at the front: **I**. Gain over A 1.39-2.8x, B 1.64-3.9x, C 1.18-1.47x, D 0.89-1.84x, F 0.85-1.16x, G 0.91-2.1x, J 0.95-2.0x, K 1.18-2.2x, L 1.43-2.3x. Slower than D in "200 items, front heavy, 2 threads" (compiled with AVX-512), F in "200 items, front heavy, 8 threads" (compiled for plain x86-64).
- size: thousands of items; order: all cost about the same: **A** (`eigen-122`). Gain over B 1.98-4.9x, C 1.95-5.7x, D 0.94-1.13x, E 0.86-1.11x, F 1.10-1.17x, G 0.88-1.04x, H 0.86-1.01x, I 1.02-1.26x, J 0.84-1.06x, K 1.93-5.8x, L 2.3-7.1x. Slower than E in "100000 items, even, 8 threads" (compiled for plain x86-64), G in "100000 items, even, 8 threads" (compiled for plain x86-64), H in "100000 items, even, 8 threads" (compiled for plain x86-64), J in "100000 items, even, 8 threads" (compiled for plain x86-64).
- size: thousands of items; order: a few cost far more, or the dear ones lie together: **J**. Gain over A 1.01-5.2x, B 1.88-7.2x, C 1.14-3.4x, D 1.00-1.19x, E 0.97-2.1x, F 1.02-1.35x, G 0.98-1.14x, H 0.97-2.4x, I 1.02-1.16x, K 1.21-3.8x, L 1.33-3.9x.
- Anything else: **J**, the best over all measured cases without special needs. Gain over A 0.70-5.2x. Slower than A in "200 items, even, 8 threads" (compiled for plain x86-64).

## Notes

- See the path `pieces-for-a-pool-of-workers` if one picture must be cut and each cut costs work.
- See the path `parts-of-very-different-size-as-tasks` if the cost of a part follows from its number of rows and each task costs a fixed amount.
- See the path `pieces-of-work-on-several-threads` if it is open whether threads are used at all, and how many.
- Items of about 15 ns; the start of the threads is not in the time. Results that are added up must not depend on the order.
