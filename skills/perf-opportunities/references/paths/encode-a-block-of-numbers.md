# Encode a block of numbers

Problem: Encode a block of 64-bit numbers of a time series small, and decode it again.

Search words: delta-of-delta, gorilla, varint, bit packing, timestamp

## Versions

- **A**: differences of differences in variable length, always packed by a general compressor
- **B** `duckdb-072`: a first test finds blocks of one value or of one steady step and stores a mark for them
- **C** `duckdb-068`: a pass over the block picks first or second differences
- **D** `rocksdb-063`: the packed form is kept only if the block is long enough and it saves enough
- **E** `duckdb-072` + `duckdb-068` + `rocksdb-063`: all three
- **F** `duckdb-072` + `duckdb-068` + `rocksdb-063`: all three; one pass tests for equal values, another one for a steady step
- **G** `duckdb-070`: groups of 32; the smallest number is subtracted, and each rest takes as many bits as the largest one needs
- **H** `duckdb-111`: a mark for one value or a steady step, else the plain 8-byte numbers. Not if the encoded blocks must be small.

## Go straight to

- shape: all equal or a steady step: **B** (`duckdb-072`). Gain over A 2.7-49x, C 2.7-44x, D 1.55-44x, E 0.96-1.16x, F 0.81-1.29x, G 1.49-38x, H 0.95-1.29x. Slower than F in "all equal, 8 numbers, encode" (compiled for plain x86-64).
- shape: changing values; size: 8 numbers: **H** (`duckdb-111`). Gain over A 3.1-34x, B 3.1-34x, C 2.9-34x, D 1.20-11x, E 1.47-10x, F 1.71-9.4x, G 8.8-30x.
  - If the encoded blocks must be small: **D** (`rocksdb-063`). Gain over A 1.02-12x, B 0.95-12x, C 1.04-12x, E 0.91-1.39x, F 0.80-1.56x, G 1.95-11x. Slower than F in "random numbers, 8 numbers, decode" (compiled with AVX-512).
- shape: changing values; size: 256 numbers or more; use: encode: **H** (`duckdb-111`). Gain over A 8.1-72x, B 8.0-71x, C 7.7-70x, D 8.1-73x, E 7.7-71x, F 7.8-70x, G 29-50x.
  - If the encoded blocks must be small: **A**. Gain over B 0.99-1.04x, C 0.94-1.08x, D 0.99-1.02x, E 0.94-1.11x, F 0.95-1.04x, G 0.55-3.6x. Slower than G in "random numbers, 8192 numbers, encode" (compiled for plain x86-64).
- shape: changing values; size: 256 numbers or more; use: decode: **H** (`duckdb-111`). Gain over A 9.4-63x, B 9.4-63x, C 8.4-63x, D 9.2-61x, E 8.3-61x, F 8.3-61x, G 12-29x.
  - If the encoded blocks must be small: **G** (`duckdb-070`). Gain over A 0.63-2.4x, B 0.62-2.4x, C 0.56-2.4x, D 0.61-2.3x, E 0.55-2.4x, F 0.55-2.3x. Slower than A in "gauge that wanders, 8192 numbers, decode" (compiled with AVX-512), B in "gauge that wanders, 8192 numbers, decode" (compiled with AVX-512), C in "gauge that wanders, 8192 numbers, decode" (compiled with AVX-512), D in "gauge that wanders, 8192 numbers, decode" (compiled with AVX-512), E in "gauge that wanders, 8192 numbers, decode" (compiled with AVX-512), F in "gauge that wanders, 8192 numbers, decode" (compiled with AVX-512).
- use: bytes for a number; shape: changing values; size: 256 numbers or more (fewest bytes per number): **G** (`duckdb-070`). Gain over A 1.14-1.48x, B 1.14-1.48x, C 1.14-1.46x, D 1.14-1.47x, E 1.14-1.45x, F 1.14-1.45x, H 0.96-12x.
- Anything else: **E** (`duckdb-072` + `duckdb-068` + `rocksdb-063`), the best over all measured cases without special needs. Gain over A 0.90-51x. Slower than A in "counter with jitter, 256 numbers, encode" (compiled for plain x86-64).

## Notes

- See the path `rising-time-stamps-in-packed-blocks` if the numbers only rise, and single ones are read without decoding a block.
- The last group of G is filled up to 32 numbers.
- A block must hold at least one number.
