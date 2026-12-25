# Filter column by bitmap

Problem: Copy the values of a column whose bit is set in a bitmap to the front of a new array.

Search words: selection, compress store, null bitmap

## Versions

- **A**: each bit is tested; the value is copied if it is set
- **B** `highway-028`: each value is stored at the end of the output; the end moves on by the bit
- **C** `polars-116`: words of 64 bits; the lowest set bit is taken and cleared until the word is zero
- **D** `polars-116`: the same, but a full word is one block copy
- **E** `polars-116` + `highway-028`: full word: block copy; fewer than 16 bits: one by one; else as in B
- **F** `polars-116`: each run of set bits in a word is one block copy
- **G** `polars-001` + `polars-116` + `highway-028`: empty ends are cut off first; if all bits between are set, one block copy, else as in E
- **H** `simdjson-070`: 8 values at a time are moved together by an order worked out with bit instructions; only the kept ones are stored. Needs AVX2. Needs BMI2.
- **I** `simdjson-070`: the same, but all 8 are stored. Needs AVX2. Needs BMI2.
- **J** `simdjson-070`: the order comes from a table with 256 rows; all 8 are stored. Needs AVX2.
- **K** `simdjson-070`: the compress instruction packs 16 values in a register; all 16 are stored. Needs AVX-512.
- **L** `simdjson-070`: the compress instruction writes straight to memory. Needs AVX-512.

## Go straight to

- hits: about 1% of the bits are set: **C** (`polars-116`). Gain over A 8.3-40x, B 3.8-23x, D 0.81-1.38x, E 1.06-1.42x, F 1.49-3.1x, G 1.13-1.88x, H 1.72-32x, I 1.51-6.5x, J 0.99-4.6x, K 0.81-3.3x, L 14-58x. Slower than D in "262144 16-byte, 1%" (compiled for plain x86-64), K in "4194304 u32, 1%" (compiled with AVX-512).
- size: values of 4 bytes; hits: half of the bits or more are set, or runs of them:
  - Compiled for plain x86-64: **J** (`simdjson-070`). Gain over A 4.0-44x, B 1.89-4.2x, C 3.1-5.4x, D 1.53-4.9x, E 1.38-4.5x, F 1.20-19x, G 1.41-4.6x, H 2.8-5.9x, I 1.01-1.27x.
    - On a processor without AVX2: **E** (`polars-116` + `highway-028`). Gain over A 2.9-9.9x, B 0.94-2.5x, C 0.92-2.5x, D 0.94-1.62x, F 0.70-4.2x, G 0.97-1.02x. Slower than F in "4194304 u32, runs" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **K** (`simdjson-070`). Gain over A 3.9-65x, B 1.45-5.4x, C 1.94-7.1x, D 1.37-5.2x, E 1.19-4.9x, F 1.29-29x, G 1.20-5.0x, H 0.98-2.4x, I 0.97-2.2x, J 0.99-1.29x, L 6.1-23x.
- size: values of 16 bytes; hits: about half of the bits are set, in no order: **C** (`polars-116`). Gain over A 9.2-13x, B 0.92-1.16x, D 1.05-1.22x, E 0.97-1.15x, F 3.0-4.4x, G 0.99-1.15x.
- size: values of 16 bytes; hits: nearly all bits are set, or runs of them: **F** (`polars-116`). Gain over A 2.2-3.6x, B 0.95-1.77x, C 1.08-1.79x, D 1.12-1.22x, E 0.94-1.34x, G 0.92-1.34x.
- shape: the set bits form one part without gaps: **G** (`polars-001` + `polars-116` + `highway-028`). Gain over A 5.8-34x, B 2.9-18x, C 1.22-9.3x, D 1.07-1.82x, E 0.98-1.87x, F 1.03-2.6x, H 2.1-24x, I 1.81-5.7x, J 1.44-3.8x, K 1.44-2.6x, L 15-57x.
- Anything else: **D** (`polars-116`), the best over all measured cases without special needs. Gain over A 1.84-38x.

## Notes

- See the path `filter-columns-by-rows-or-mask` if there is one byte for each row, or a list of rows.
- B, E, G, I, J and K store more than they keep: the output needs room for a whole step behind its end.
- C to L need zeros in the bits behind the last value: other bits there make them read behind the end of the column. Clear them first.
- L was measured on a processor (Zen 4) that is slow at this one instruction; others may be much faster at it.
