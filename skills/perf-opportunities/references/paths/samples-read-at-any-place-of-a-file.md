# Samples read at any place of a file

Problem: A program asks for single samples of a file by their position; a buffer holds a part of the file.

Search words: buffered read, read-ahead, seek

## Versions

- **A**: a miss loads the buffer from the asked position on
- **B** `duckdb-119`: a miss loads the block that holds the position; blocks begin at multiples of the size of the buffer
- **C**: a miss loads the buffer so that the asked position lies in its middle
- **D** `duckdb-119`: eight blocks of an eighth of the size each; the low bits of the block number say which one a block may replace
- **E**: the whole file is read into memory once. Takes more memory.

## Go straight to

- order: forwards: **E**. Gain over A 2.8-9.5x, B 3.9-10x, C 4.0-16x, D 6.6-56x.
  - If memory is tight: **A**. Gain over B 1.05-1.37x, C 1.42-1.72x, D 2.3-5.9x.
- order: backwards: **E**. Gain over A 2280-3661x, B 2.7-9.4x, C 3.8-16x, D 5.2-55x.
  - If memory is tight: **B** (`duckdb-119`). Gain over A 241-1334x, C 1.40-1.66x, D 1.90-5.8x.
- order: near a place that moves slowly, or to and fro over one place: **E**. Gain over A 5.9-31x, B 38-296x, C 1.83-11x, D 2.5-38x.
  - If memory is tight: **C**. Gain over A 1.49-12x, B 18-74x, D 1.05-3.5x.
- order: two places far apart in turn: **E**. Gain over A 2223-3768x, B 2225-3739x, C 2218-3789x, D 5.4-39x.
  - If memory is tight: **D** (`duckdb-119`). Gain over A 59-697x, B 59-692x, C 59-701x.
- order: any place: **E**. Gain over A 3238-6900x, B 3050-6369x, C 3232-6925x, D 2937-3413x.
  - If memory is tight: **D** (`duckdb-119`). Gain over A 1.08-2.0x, B 1.03-1.89x, C 1.08-2.1x.
- Anything else: **D** (`duckdb-119`), the best over all measured cases without special needs. Gain over A 0.17-701x. Slower than A in "buffer of 1024, forwards" (compiled for plain x86-64).

## Notes

- See the path `buffer-of-a-newly-opened-reader` if readers are opened often.
- The file lay in the cache of the system here, so a load cost a system call and a copy. A real disk or a network makes each load far dearer.
- Reading the file into memory was not timed for E.
- At any place no small buffer helps: a smaller one, or a read of only the wanted sample, moves less.
- In D two places that belong to the same one of the eight blocks push each other out again and again.
- A place outside of the file reads as 0 in A to D. E needs a test for it.
- Backwards, A loads at nearly every read, and B once for each block.
