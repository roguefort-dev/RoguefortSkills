# Random read of small integers

Problem: Read single numbers at random places of a big table of 64-bit whole numbers that are mostly small.

Search words: bit-packed, varint, page, random access

## Versions

- **A**: 64 bits for each number
- **B** `redis-076`: one width for the whole table: the narrowest of 8, 16, 32 and 64 bits that holds the largest number
- **C** `envoy-047`: one number of bits for the whole table, packed without gaps; a read loads 8 bytes, shifts and masks
- **D** `duckdb-070`: groups of 128 numbers with a smallest value and a number of bits for each group; a read looks at the group first
- **E** `envoy-047`: a list of the different values, and for each place its number in this list, packed in as few bits as possible. Not if there are more than a few thousand different values.

## Go straight to

- size: up to about 32 KB at 64 bits for each number: **A**. Gain over B 0.90-1.43x, C 0.97-1.70x, D 1.72-5.4x, E 2.0-2.2x.
- size: megabytes and more; shape: all numbers small; use: reads that do not wait for each other:
  - Compiled for plain x86-64: **B** (`redis-076`). Gain over A 1.07-1.63x, C 1.04-1.30x, D 2.9-4.1x, E 1.32-1.82x.
  - Compiled with AVX-512 allowed: **C** (`envoy-047`). Gain over A 1.03-3.5x, B 0.91-2.1x, D 3.6-7.6x, E 1.22-3.1x.
- size: megabytes and more; shape: a few huge numbers between small ones, or numbers that rise slowly; use: reads that do not wait for each other: **A**. Gain over B 1.00-1.16x, C 0.79-1.51x, D 1.99-3.9x, E 0.91-1.41x. Slower than C in "4194304 values rising slowly" (compiled with AVX-512).
- size: megabytes and more; shape: all numbers small; use: each read needs the result of the one before: **C** (`envoy-047`). Gain over A 1.15-3.5x, B 0.82-1.31x, D 1.01-1.62x, E 1.01-1.38x. Slower than B in "262144 values below 1000, each read needs the last" (compiled for plain x86-64).
- size: megabytes and more; shape: a few huge numbers between small ones, or numbers that rise slowly; use: each read needs the result of the one before: **D** (`duckdb-070`). Gain over A 1.11-4.0x, B 1.13-4.2x, C 1.11-3.3x, E 1.01-1.13x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `numbers-with-a-common-step-in-few-bits` if the numbers have a common step, or space counts more than time.
- See the path `packed-numbers-of-one-width` if long runs are read, not single numbers.
- Packed bits are read with one load of 8 bytes: this holds up to 57 bits for each number, and the table needs 8 spare bytes at its end.
- At sizes near the last cache the times of all versions differ much from run to run; the gains there are rough.
