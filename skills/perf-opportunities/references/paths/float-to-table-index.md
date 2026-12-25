# Float to table index

Problem: Turn a float into the index of a table, limited to the ends of the table, and read the entry.

Search words: clamp, float to int, saturating, nan

## Versions

- **A**: the float is limited with the minimum and maximum functions of the library, then converted
- **B**: the float is limited with two compares, then converted
- **C** `cmsisdsp-031`: the minimum and maximum instructions of the processor, then the plain conversion instruction
- **D**: a conversion that saturates, then the whole number is limited
- **E**: the plain conversion instruction, then the whole number is limited. Not if values can be NaN or lie beyond 32 bits.
- **F** `ffmpeg-110`: the bits of the float are limited as a whole number, then converted. Not if values can be NaN.
- **G** `ffmpeg-068`: the table is made longer at both ends with copies of its first and last entry; no limit. Not if values can lie further outside than one table length, or be NaN. Takes more memory.

## Go straight to

- use: values lie in the table or near it:
  - Compiled for plain x86-64: **G** (`ffmpeg-068`). Gain over A 2.8-8.7x, B 3.5-13x, C 1.12-1.13x, D 2.2-9.6x, E 1.75-1.78x, F 2.3-9.3x.
    - If values can lie further outside than one table length, or be NaN: **C** (`cmsisdsp-031`). Gain over A 2.5-7.7x, B 3.1-12x, D 2.0-8.5x, E 1.57-1.58x, F 2.0-8.3x.
  - Compiled with AVX-512 allowed: **C** (`cmsisdsp-031`). Gain over A 1.82-6.6x, B 2.7-10x, D 2.1-9.6x, E 1.73-1.74x, F 3.0x, G 0.98-1.00x.
- use: values can be NaN or huge: **C** (`cmsisdsp-031`). Gain over A 4.6-6.0x, B 7.9-8.9x, D 6.2-6.8x, E 1.58-1.74x.
- Anything else: **C** (`cmsisdsp-031`), the best over all measured cases without special needs. Gain over A 1.82-7.7x.

## Notes

- See the path `small-floats-rounded-to-bytes` if the float has to be rounded and not cut.
- See the path `sums-limited-to-a-byte` if whole numbers are limited to the range of a byte.
- See the path `floats-of-a-range-counted-in-bins` if the values are counted and those outside are left out.
- B needs a conversion that gives 0 for NaN; in some languages the result is not defined.
- C depends on the order of the operands: the maximum with 0 comes first and must give 0 for NaN.
- The compiler may turn the compares of A, B, D and F into branches. Then they are much slower when values lie outside in no order; C has nothing that can become a branch.
