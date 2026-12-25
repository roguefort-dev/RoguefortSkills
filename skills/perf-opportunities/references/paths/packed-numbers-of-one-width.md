# Packed numbers of one width

Problem: Read a run of whole numbers that all have the same width of 1 to 31 bits and lie in memory without gaps.

Search words: bit unpacking, bit-packed, frame of reference, unaligned

## Versions

- **A**: a loop over the bytes of each number, with a test for the end each time
- **B** `pebble-039`: one load of 8 bytes for each number, then a shift and a mask; the end is tested each time
- **C** `pebble-039` + `ffmpeg-257`: the same, but the end is tested once in front of the loop
- **D**: a stock of up to 64 bits, filled again when too few are left
- **E** `duckdb-070`: a routine for each width reads 8 numbers at a time; all places and shifts are constants
- **F** `duckdb-070`: a routine for each width reads 32 numbers at a time from whole words of 32 bits
- **G** `ffmpeg-175`: one shuffle brings the bytes of 8 numbers into their lanes, then each lane is shifted; up to 25 bits, wider numbers go another way. Needs AVX2.

## Go straight to

- size: about 10 numbers: **B** (`pebble-039`). Gain over A 1.70-8.1x, C 0.98-1.13x, D 0.90-1.42x, E 0.94-1.17x, F 0.98-1.28x, G 0.93-1.20x.
- size: a thousand numbers or more; shape: up to 25 bits, and the run reaches the border of a byte after a few numbers: **G** (`ffmpeg-175`). Gain over A 17-59x, B 7.5-9.7x, C 7.1-9.3x, D 4.1-10x, E 1.69-5.9x, F 2.6-11x.
  - On a processor without AVX2: **E** (`duckdb-070`). Gain over A 5.2-18x, B 2.1-2.9x, C 2.0-2.8x, D 1.40-3.1x, F 0.77-1.76x. Slower than F in "8 bits, 1000 numbers, from a byte" (compiled for plain x86-64).
- size: a thousand numbers or more; shape: 8 or 24 bits, but the run starts inside a byte, so it never reaches the border of one: **E** (`duckdb-070`). Gain over A 4.9-12x, B 1.44-1.50x, C 1.35-1.41x, D 1.02-1.60x, F 0.95-1.07x, G 0.91-0.98x.
- size: a thousand numbers or more; shape: more than 25 bits: **E** (`duckdb-070`). Gain over A 14-29x, B 1.62-2.8x, C 1.53-2.7x, D 1.74-3.6x, F 1.76-2.2x.
- Anything else: **E** (`duckdb-070`), the best over all measured cases without special needs. Gain over A 1.64-29x.

## Notes

- See the path `numbers-of-ten-or-twelve-bits` if the width is 4 to 12 bits and known beforehand.
- See the path `unpack-short-blocks-of-values` if the numbers have at most 8 bits and lie in a block of 16 bytes.
- See the path `numbers-as-differences-in-blocks` if you can still choose how the numbers are stored.
- See the path `random-read-of-small-integers` if single numbers at random places are read.
- The loads reach behind the last number: keep 16 spare bytes there, or read the last numbers one by one.
- The routines for 8 or 32 numbers begin at the border of a byte; read single numbers until the run gets there. A run that starts inside a byte never does with a width of whole bytes, and with other even widths it depends on the first bit; then all numbers are read one by one.
