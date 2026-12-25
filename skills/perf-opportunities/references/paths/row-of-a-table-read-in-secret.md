# Row of a table read in secret

Problem: Read one row of a small table so that neither the time nor the memory accesses show which row it was.

Search words: cache timing, side channel, conditional move, masked

## Versions

- **A**: every byte of every row is masked and collected in the output; each mask passes a barrier that hides it from the compiler
- **B**: the same with words of 8 bytes, and a barrier for each word
- **C** `boringssl-065`: row by row, with one barrier for the mask of a row
- **D** `ffmpeg-088`: two columns at a time are collected in registers over all rows, then stored
- **E** `ffmpeg-088`: the same with four columns
- **F** `netty-097`: row by row, with masks and words of 32 bytes. Needs AVX2.
- **G** `ffmpeg-088` + `netty-097`: up to 16 columns at a time in four registers of 32 bytes, over all rows, then stored. Needs AVX2.

## Go straight to

- size: rows of 96 bytes: **G** (`ffmpeg-088` + `netty-097`). Gain over A 7.7-41x, B 1.77-5.3x, C 0.88-2.2x, D 1.01-2.2x, E 0.76-1.80x, F 1.00-2.3x. Slower than C in "8 rows of 96 bytes, one table" (compiled with AVX-512), E in "8 rows of 96 bytes, one table" (compiled with AVX-512).
  - On a processor without AVX2: **E** (`ffmpeg-088`). Gain over A 5.5-23x, B 1.25-2.9x, C 0.99-1.22x, D 1.15-1.22x.
- size: rows of 512 bytes; use: the same table again and again: **G** (`ffmpeg-088` + `netty-097`). Gain over A 58-76x, B 7.2-9.5x, C 1.42-3.1x, D 2.1-3.3x, E 1.23-2.6x, F 1.21-1.43x.
  - On a processor without AVX2: **E** (`ffmpeg-088`). Gain over A 26-31x, B 3.2-3.9x, C 1.02-1.27x, D 1.17-1.31x.
- size: rows of 512 bytes; use: a new table each time: **F** (`netty-097`). Gain over A 19x, B 2.5-2.6x, C 1.01-1.24x, D 2.7-3.0x, E 1.96-3.3x, G 1.35-1.68x.
  - On a processor without AVX2: **C** (`boringssl-065`). Gain over A 15x, B 2.1x, D 2.4x, E 2.7x.
- Anything else: **E** (`ffmpeg-088`), the best over all measured cases without special needs. Gain over A 5.5-52x.

## Notes

- See the path `equality-of-secret-bytes` if two secret strings are compared.
- See the path `two-buffers-swapped-by-a-secret-bit` if two buffers change places or stay.
- See the path `rotate-by-a-secret-amount` if the buffer is turned by a secret amount, not read from a table.
- See the path `large-table-of-points-read-in-secret` if the rows are large numbers in words of 51 bits, or the table is far larger than the cache.
- No version is safe by its source alone. A new compiler can bring a branch back, so look at the machine code of the program you ship.
- A plain copy of the one row is much faster than G, but it shows the row through the cache. Take it if the row number is public.
- The length of a row must be a multiple of 32 bytes for E, F and G, and of 16 bytes for D. D, E and G keep the masks of all rows in an array, here of 64 at most.
