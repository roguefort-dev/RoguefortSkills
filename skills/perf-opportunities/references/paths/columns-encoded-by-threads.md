# Columns encoded by threads

Problem: Encode the columns of a block, each on its own, with scratch buffers that every column needs.

Search words: per-thread, thread-local

## Versions

- **A**: one thread and one scratch; each output grows as it is written
- **B**: one thread and one scratch; the outputs get their full room first
- **C**: 4 threads and one scratch behind a lock. Needs several free threads.
- **D** `ffmpeg-210`: 4 threads take the next column; a new scratch for each column. Needs several free threads.
- **E** `ffmpeg-210`: the same, a scratch for each column that is kept. Needs several free threads.
- **F** `ffmpeg-210` + `netty-077` + `duckdb-148`: the same, a scratch for each thread. Needs several free threads.
- **G** `ffmpeg-210` + `netty-077` + `duckdb-148` + `mold-089`: the same, and the outputs get their full room in order before the threads begin. Needs several free threads.
- **H** `ffmpeg-210` + `netty-077` + `duckdb-148`: 8 threads, a scratch for each thread. Needs several free threads.
- **I** `ffmpeg-210` + `netty-077` + `duckdb-148` + `mold-089`: 8 threads, a scratch for each, room made in order before. Needs several free threads.

## Go straight to

- size: 4 columns of about 2,000 rows: **B**. Gain over A 1.19x, C 5.7-9.0x, D 4.5-8.5x, E 4.5-8.2x, F 4.5-8.1x, G 5.5-8.5x, H 5.9-9.0x, I 5.7-8.4x.
- size: 32 columns of about 2,000 rows:
  - Compiled for plain x86-64: **H** (`ffmpeg-210` + `netty-077` + `duckdb-148`). Gain over A 1.35x, B 1.08x, C 3.2x, D 1.22x, E 1.22x, F 1.25x, G 1.08x, I 0.97x.
    - On one thread: **B**. Gain over A 1.25x.
  - Compiled with AVX-512 allowed: **B**. Gain over A 1.33x, C 4.4x, D 1.68x, E 1.84x, F 1.53x, G 1.35x, H 1.58x, I 1.17x.
- size: columns of 25,000 rows or more: **H** (`ffmpeg-210` + `netty-077` + `duckdb-148`). Gain over A 1.23-2.7x, B 1.12-3.2x, C 1.40-3.7x, D 1.24-1.87x, E 1.07-1.54x, F 1.02-1.43x, G 0.88-1.72x, I 0.88-1.32x. Slower than G in "4 columns of 200000 rows" (compiled with AVX-512), I in "4 columns of 200000 rows" (compiled for plain x86-64).
  - On one thread: **A**. Gain over B 0.77-1.21x. Slower than B in "32 columns of 200000 rows" (compiled with AVX-512).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The threads were running already. Starting threads for each block costs far more than a small block.
- Full room means the largest size an output can have; it must be known before.
