# First byte of a class

Problem: Go through a text of bytes from one byte of a class (a comma, some signs, digits, letters) to the next.

Search words: memchr, lexer, character class, tokenizer

## Versions

- **A**: a chain of comparisons for each byte
- **B** `sqlite-100`: a table with 256 entries, one look-up for each byte
- **C** `haproxy-086`: for one value, or two that differ in one bit: 8 bytes as one word; subtract and mask show a byte that is equal
- **D** `haproxy-086` + `abseil-083`: for up to eight values: the same with a test for each value of the class
- **E** `duckdb-115`: for up to eight values: 16 bytes at a time, one comparison for each value; the search starts again behind each hit
- **F** `simdjson-037`: two tables with 16 entries, for the lower and the upper half of each byte; 16 bytes at a time. Not if the processor has no instruction for small tables in a register (SSSE3). Not if the class does not fit into two small tables (more than eight kinds of rows in the 16 x 16 square of its values).
- **G** `vectorscan-089`: the same for 16 bytes, but both look-ups in one wide register. Needs AVX2. Not if the class does not fit into two small tables (more than eight kinds of rows in the 16 x 16 square of its values).
- **H** `simdjson-037`: the two tables for 32 bytes at a time. Needs AVX2. Not if the class does not fit into two small tables (more than eight kinds of rows in the 16 x 16 square of its values).
- **I** `vectorscan-065`: two tables with 16 entries hold a bit for each of the 256 values, a third gives the bit; 16 bytes at a time. Not if the processor has no instruction for small tables in a register (SSSE3).
- **J** `vectorscan-065`: the same for 32 bytes at a time. Needs AVX2.
- **K** `vectorscan-012` + `simdjson-037` + `vectorscan-065`: the class is looked at once: a compare with a mask for one or two values, else as in H, else as in J. Needs AVX2.
- **L** `duckdb-115`: for up to eight values: 64 bytes are marked in one 64-bit number, with one comparison for each value; all hits are taken out of it before the text is read again. Not if only the next hit is wanted, or the reader skips ahead after a hit, or the text changes meanwhile.
- **M** `duckdb-115` + `simdjson-037`: marks of 64 bytes, made with the two tables of F. Not if only the next hit is wanted, or the reader skips ahead after a hit, or the text changes meanwhile. Not if the processor has no instruction for small tables in a register (SSSE3). Not if the class does not fit into two small tables (more than eight kinds of rows in the 16 x 16 square of its values).
- **N** `duckdb-115` + `simdjson-037`: the same, 32 bytes at a time. Not if only the next hit is wanted, or the reader skips ahead after a hit, or the text changes meanwhile. Needs AVX2. Not if the class does not fit into two small tables (more than eight kinds of rows in the 16 x 16 square of its values).
- **O** `duckdb-115` + `vectorscan-065`: marks of 64 bytes, made with the three look-ups of I. Not if only the next hit is wanted, or the reader skips ahead after a hit, or the text changes meanwhile. Not if the processor has no instruction for small tables in a register (SSSE3).
- **P** `duckdb-115` + `vectorscan-065`: the same, 32 bytes at a time. Not if only the next hit is wanted, or the reader skips ahead after a hit, or the text changes meanwhile. Needs AVX2.
- **Q** `duckdb-115` + `vectorscan-012`: for one value, or two that differ in one bit: marks of 64 bytes, made with one compare with a mask. Not if only the next hit is wanted, or the reader skips ahead after a hit, or the text changes meanwhile.
- **R** `duckdb-115` + `vectorscan-012`: the same, 32 bytes at a time. Not if only the next hit is wanted, or the reader skips ahead after a hit, or the text changes meanwhile. Needs AVX2.

## Go straight to

- shape: one value, or two that differ in one bit (e and E); rate: a hit every 60 bytes or more often: **R** (`duckdb-115` + `vectorscan-012`). Gain over A 2.7-6.4x, B 2.9-7.6x, C 1.40-4.3x, D 1.45-6.2x, E 1.35-3.3x, F 2.1-4.6x, G 2.4-5.4x, H 2.1-4.1x, I 2.2-4.7x, J 2.2-4.3x, K 1.76-3.6x, L 1.07-1.31x, M 1.28-1.69x, N 1.05-1.25x, O 1.28-1.78x, P 1.10-1.33x, Q 1.10-1.27x.
  - If only the next hit is wanted, or the reader skips ahead after a hit, or the text changes meanwhile: **E** (`duckdb-115`). Gain over A 1.95-2.3x, B 2.0-3.6x, C 0.97-1.40x, D 1.07-1.98x, F 1.38-1.58x, G 1.59-1.78x, H 1.25-1.56x, I 1.44-1.76x, J 1.31-1.70x, K 1.01-1.30x.
- shape: one value, or two that differ in one bit (e and E); rate: a hit every few thousand bytes: **R** (`duckdb-115` + `vectorscan-012`). Gain over A 15-19x, B 17-30x, C 5.1-5.9x, D 4.6-5.1x, E 2.0-2.6x, F 2.9-3.2x, G 2.7-3.3x, H 1.59-1.94x, I 3.5-3.8x, J 1.72-2.2x, K 1.25-1.61x, L 1.95-2.4x, M 3.0-3.4x, N 1.23-1.49x, O 3.5-3.9x, P 1.52-1.71x, Q 1.88-2.3x.
  - If only the next hit is wanted, or the reader skips ahead after a hit, or the text changes meanwhile: **K** (`vectorscan-012` + `simdjson-037` + `vectorscan-065`). Gain over A 10-12x, B 11-22x, C 3.6-4.1x, D 2.9-3.9x, E 1.45-1.63x, F 1.96-2.3x, G 2.0-2.1x, H 1.20-1.27x, I 2.3-2.8x, J 1.33-1.37x.
    - On a processor without AVX2: **E** (`duckdb-115`). Gain over A 6.9-7.5x, B 13-14x, C 2.5-2.6x, D 2.3-2.4x, F 1.43-1.49x, I 1.69-1.75x.
- shape: up to eight signs, or a few signs and all bytes above 127; rate: a hit every 60 bytes or more often: **P** (`duckdb-115` + `vectorscan-065`). Gain over A 11-23x, B 2.5-6.9x, D 2.4-10x, E 1.29-3.6x, F 1.68-4.1x, G 1.82-4.9x, H 1.70-3.7x, I 1.87-4.3x, J 1.80-3.9x, K 1.68-3.7x, L 1.06-1.32x, M 1.12-1.27x, N 0.93-0.96x, O 1.15-1.35x.
  - If only the next hit is wanted, or the reader skips ahead after a hit, or the text changes meanwhile: **E** (`duckdb-115`). Gain over A 3.6-18x, B 1.86-2.7x, D 1.68-2.8x, F 1.02-1.39x, G 1.10-1.56x, H 1.00-1.36x, I 1.16-1.46x, J 1.06-1.40x, K 1.00-1.35x.
- shape: up to eight signs, or a few signs and all bytes above 127; rate: a hit every few thousand bytes: **N** (`duckdb-115` + `simdjson-037`). Gain over A 72-181x, B 14-22x, D 7.2-11x, E 2.6-3.2x, F 2.2-2.5x, G 2.0-2.6x, H 1.22-1.53x, I 2.6-3.0x, J 1.33-1.71x, K 1.19-1.50x, L 2.9-3.4x, M 2.3-2.6x, O 2.7-2.9x, P 1.14-1.31x.
  - If only the next hit is wanted, or the reader skips ahead after a hit, or the text changes meanwhile: **K** (`vectorscan-012` + `simdjson-037` + `vectorscan-065`). Gain over A 61-129x, B 9.4-18x, D 4.8-7.4x, E 1.74-2.7x, F 1.68-1.90x, G 1.70-1.76x, H 0.98-1.03x, I 1.98-2.3x, J 1.12-1.15x.
    - On a processor without AVX2: **F** (`simdjson-037`). Gain over A 32-68x, B 9.1-9.2x, D 3.2-3.9x, E 1.17-1.42x, I 1.17-1.18x.
      - If the processor has no instruction for small tables in a register (SSSE3): **E** (`duckdb-115`). Gain over A 23-58x, B 6.4-7.8x, D 2.7-2.8x.
- shape: a larger class with structure (digits, letters, all but blanks): **N** (`duckdb-115` + `simdjson-037`). Gain over A 2.8-55x, B 2.6-22x, F 1.78-4.4x, G 1.92-5.1x, H 1.22-3.9x, I 2.0-4.5x, J 1.32-4.1x, K 1.22-3.9x, M 1.17-2.5x, O 1.20-2.9x, P 1.05-1.30x.
  - If only the next hit is wanted, or the reader skips ahead after a hit, or the text changes meanwhile: **J** (`vectorscan-065`). Gain over A 1.43-31x, B 1.36-16x, F 0.91-1.71x, G 0.98-1.57x, H 0.87-0.97x, I 1.03-2.0x, K 0.86-0.97x. Slower than H in "letters and digits, every 3000" (compiled with AVX-512), K in "letters and digits, every 3000" (compiled with AVX-512).
    - On a processor without AVX2: **F** (`simdjson-037`). Gain over A 1.45-18x, B 1.93-9.2x, I 1.10-1.18x.
      - If the processor has no instruction for small tables in a register (SSSE3): **A**. Gain over B 0.50-1.79x. Slower than B in "letters and digits, every 3000" (compiled for plain x86-64).
- shape: many values without any order: **P** (`duckdb-115` + `vectorscan-065`). Gain over B 2.5-19x, I 1.91-4.3x, J 1.16-3.9x, K 1.11-3.9x, O 1.15-2.4x.
  - If only the next hit is wanted, or the reader skips ahead after a hit, or the text changes meanwhile: **J** (`vectorscan-065`). Gain over B 1.37-16x, I 1.04-2.0x, K 0.95-1.00x.
    - On a processor without AVX2: **I** (`vectorscan-065`). Gain over B 1.76-7.9x.
      - If the processor has no instruction for small tables in a register (SSSE3): **B** (`sqlite-100`).
- Anything else: **B** (`sqlite-100`), the best over all measured cases without special needs. Gain over A 0.51-13x. Slower than A in "one value, every 3000" (compiled for plain x86-64).

## Notes

- See the path `characters-of-a-set-in-16-bit-text` if the text has 16-bit units.
- See the path `rare-16-bit-characters-of-any-script` if the text has 16-bit characters.
- See the path `wide-letter-found-by-one-byte` if one letter is looked for in a text with 16 bits for each.
- See the path `end-of-a-name-in-source-text` for the end of a name, which mostly comes after a few bytes.
- See the path `replace-one-character` if one byte value is replaced by another in the whole text.
- See the path `skip-characters-of-a-set` if the caller names the characters at run time.
- Marks of 64 bytes are wrong as soon as the text changes. If you keep them between two calls, keep their place as well.
- The last bytes of the text are done one by one.
- In C and D only the lowest mark is sure; marks above it can be wrong.
- The two small tables hold eight groups of values. All bytes above 127 need one test together, the top bit.
- Measured on random bytes.
- In a build for AVX-512 the compiler can put the answers of the comparisons in E and L into mask registers, which took up to 2.1x as long in an earlier test. The times are for answers that stay in vector registers, which an assembly instruction makes sure of.
