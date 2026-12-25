# Width of packed numbers

Problem: Choose the form in which blocks of 32-bit numbers are packed with one width for each block, pack them and unpack them.

Search words: bit packing, frame of reference, patched

## Versions

- **A**: the width is that of the largest number
- **B** `duckdb-070`: the smallest number is taken off first
- **C** `tantivy-105`: the smallest number is taken off, and the rest is divided by the greatest common divisor
- **D** `velox-026`: one OR and one AND over the block show which bits differ; only the span from the lowest to the highest of them is stored, the common bits once

## Go straight to

- shape: any numbers below a limit, or numbers with one value far off; use: the size counts (fewest bits): **A**. Gain over B 1.00x, C 1.00x, D 1.00x.
- shape: addresses or flags, where low and high bits are the same in all numbers; use: the size counts (fewest bits): **C** (`tantivy-105`). Gain over A 2.2-10x, B 1.43-4.0x, D 1.00x.
- shape: multiples of a number that is no power of two; use: the size counts (fewest bits): **C** (`tantivy-105`). Gain over A 1.40x, B 1.40x, D 1.27x.
- shape: slowly rising numbers; use: the size counts (fewest bits): **B** (`duckdb-070`). Gain over A 2.7-2.8x, C 1.00x, D 1.08-1.10x.
- use: the time to find the form and to pack counts:
  - Compiled for plain x86-64: **A**. Gain over B 0.93-1.28x, C 1.03-8.1x, D 0.85-1.17x. Slower than D in "three flags in the middle, others fixed, 4 blocks: find the form and pack" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **D** (`velox-026`). Gain over A 0.95-1.44x, B 0.95-1.14x, C 0.93-9.2x.
- use: the time to unpack counts; size: a million numbers or more; shape: equal numbers, addresses or flags, which a better form makes much narrower: **D** (`velox-026`). Gain over A 1.12-2.2x, B 0.87-1.55x, C 0.89-1.26x. Slower than B in "one value, 8192 blocks: unpack" (compiled for plain x86-64), C in "three flags in the middle, others fixed, 8192 blocks: unpack" (compiled for plain x86-64).
- use: the time to unpack counts; size: fewer numbers, or data for which no form is much narrower: **A**. Gain over B 0.83-1.11x, C 0.93-1.17x, D 0.93-1.14x. Slower than B in "rising numbers of 3 blocks each, 8192 blocks: unpack" (compiled for plain x86-64).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `numbers-with-a-common-step-in-few-bits` if the numbers are read at random places and the common step is known.
- See the path `range-test-on-stored-steps` if the packed numbers are only tested against a range.
- See the path `width-that-fits-most-values` if a few large numbers may be stored apart.
- See the path `widest-signed-number-of-a-block` if the numbers have a sign and only the width is asked for.
- If all numbers of a block are equal, B to D store no bits at all.
- The divisor costs one step of a gcd for each number until it is 1. That is most of the time of C where a common divisor exists.
- One value far off makes the block wide in every version.
