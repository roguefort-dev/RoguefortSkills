# Small float table for each lane

Problem: Every index picks one of the 8 or 16 floats of a small table.

Search words: permute, palette

## Versions

- **A**: one load for each index
- **B**: the same loop, compiled with AVX2 switched on. Needs AVX2.
- **C**: a gather instruction with 8 indexes. Needs AVX2. Not if an index can lie outside of the table and is not limited before.
- **D** `libjxl-062`: for 8 floats: two registers hold the low and the high halves of the floats; two byte shuffles look up 4 floats and an OR joins them. Not if a processor without SSSE3 must run it. Not if an index can lie outside of the table and is not limited before.
- **E** `libjxl-062`: the same with 8 lanes at a time. Needs AVX2. Not if an index can lie outside of the table and is not limited before.
- **F**: for 8 floats: the whole table lies in one register, and one permute instruction looks up 8 lanes. Needs AVX2.
- **G** `libjxl-062`: for 16 floats: four registers hold the low and the high halves of the floats; four byte shuffles, then a select by bit 3 of the index. Needs AVX2. Not if an index can lie outside of the table and is not limited before.
- **H** `ispc-050`: for 16 floats: each half of the table lies in a register; two permutes and a select by bit 3 of the index. Needs AVX2.

## Go straight to

- size: a table of 8 floats: **F**. Gain over A 2.3-7.0x, B 1.88-8.3x, C 1.89-7.1x, D 1.33-3.7x, E 1.17-1.92x.
  - On a processor without AVX2: **D** (`libjxl-062`). Gain over A 1.65-1.87x.
    - If a processor without SSSE3 must run it: **A**.
- size: a table of 16 floats: **H** (`ispc-050`). Gain over A 2.1-6.3x, B 1.80-7.6x, C 1.77-6.3x, G 1.26-2.9x.
  - On a processor without AVX2: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `table-of-16-numbers` for 16 entries on a processor with AVX-512, where one permute instruction is enough.
- An index outside of the table can give a wrong float in D, E and G and reads outside of the table in C. The others use only its lowest three bits, or four with 16 floats, as measured here.
