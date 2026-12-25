# Large table emptied between tasks

Problem: Give each task a large table that contains only zeros.

Search words: memset, calloc, mmap

## Versions

- **A**: one thread writes zeros over the whole table
- **B** `ppsspp-172`: 4 threads write zeros. Needs several free threads.
- **C** `ppsspp-172`: 8 threads write zeros. Needs several free threads.
- **D** `dolphin-178`: a flag says whether anybody has written; a clean table is handed out as it is
- **E** `dolphin-178` + `ppsspp-172`: the flag, and 8 threads for a dirty table. Needs several free threads.
- **F** `jemalloc-125`: a flag for each 64 KB; only dirty parts are cleared
- **G** `dolphin-285`: a flag as in D; a dirty table is given back to the system, which hands out new pages of zeros

## Go straight to

- size: about 1 MB: **F** (`jemalloc-125`). Gain over A 1.42-8.6x, B 3.0-7.2x, C 2.1-4.4x, D 1.05-1.85x, E 1.05-2.4x, G 2.3-22x.
- size: 16 MB; rate: few tasks write into the table:
  - Compiled for plain x86-64: **F** (`jemalloc-125`). Gain over A 8.9-9.7x, B 8.1-8.8x, C 1.49-1.60x, D 1.00-1.02x, E 0.97-1.00x, G 1.55-1.61x.
  - Compiled with AVX-512 allowed: **E** (`dolphin-178` + `ppsspp-172`). Gain over A 11-12x, B 10-11x, C 1.79-1.92x, D 1.21-1.24x, F 1.11-1.12x, G 1.91-1.98x.
    - On one thread: **F** (`jemalloc-125`). Gain over A 9.9-11x, D 1.08-1.12x, G 1.72-1.77x.
- size: 16 MB; rate: half of the tasks or more write into the table: **E** (`dolphin-178` + `ppsspp-172`). Gain over A 3.8-7.7x, B 3.6-7.1x, C 1.02-1.61x, D 3.4-4.3x, F 1.65-2.3x, G 3.8-22x.
  - On one thread: **F** (`jemalloc-125`). Gain over A 1.82-4.4x, D 1.58-2.2x, G 1.86-13x.
- size: hundreds of MB; use: only the wait for the empty table counts; rate: few tasks write at all: **F** (`jemalloc-125`). Gain over A 15-27x, B 12-13x, C 12x, D 1.52-2.4x, E 1.25-1.31x, G 2.4-3.4x.
- size: hundreds of MB; use: only the wait for the empty table counts; rate: half of the tasks or more write: **G** (`dolphin-285`). Gain over A 2.2-4.0x, B 2.1-3.8x, C 2.2-3.9x, D 2.1-2.5x, E 1.84-2.3x, F 1.50-1.79x.
- size: hundreds of MB; use: the time of the writes counts too: **F** (`jemalloc-125`). Gain over A 1.25-26x, B 1.21-12x, C 1.24-12x, D 1.31-2.4x, E 1.22-1.30x, G 1.42-3.4x.
- Anything else: **F** (`jemalloc-125`), the best over all measured cases without special needs. Gain over A 1.25-27x.

## Notes

- See the path `first-use-of-large-buffer` if the code asks the allocator for a new zeroed buffer for each job, and it is not settled that one buffer is kept.
- Every write must set the flag (in F the one of its part), also a write through a pointer that was handed out.
- G moves the cost to the first write of each page. The table can get another address, so no old pointer to it may stay in use.
- The tasks write only a few thousand numbers each. If a task writes everywhere, the flags of F save nothing.
- The threads of B, C and E must wait in a pool.
