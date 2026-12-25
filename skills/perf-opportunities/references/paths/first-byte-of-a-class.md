# First byte of a class

Problem: Go through a text from one byte of a class (digits, some signs) to the next.

## Versions

- **A**: a table with 256 entries, one look-up for each byte
- **B** `haproxy-086`: 8 bytes as one word; subtract and mask show a byte that is equal. Not if the class has more than two values, or two that differ in more than one bit.
- **C** `simdjson-037`: two tables with 16 entries, for the lower and the upper half of each byte; 16 bytes at a time. Not if the processor has no instruction for small tables in a register (SSSE3). Not if the class does not fit into two small tables (more than eight kinds of rows in the 16 x 16 square of its values).
- **D** `vectorscan-089`: the same for 16 bytes, but both look-ups in one wide register. Needs AVX2. Not if the class does not fit into two small tables (more than eight kinds of rows in the 16 x 16 square of its values).
- **E** `simdjson-037`: the two tables for 32 bytes at a time. Needs AVX2. Not if the class does not fit into two small tables (more than eight kinds of rows in the 16 x 16 square of its values).
- **F** `vectorscan-065`: two tables with 16 entries hold a bit for each of the 256 values, a third gives the bit; 16 bytes at a time. Not if the processor has no instruction for small tables in a register (SSSE3).
- **G** `vectorscan-065`: the same for 32 bytes at a time. Needs AVX2.
- **H** `vectorscan-012` + `simdjson-037` + `vectorscan-065`: the class is looked at once: a compare with a mask for one or two values, else as in E, else as in G. Needs AVX2.

## Go straight to

- shape: one value, or two that differ in one bit (e and E): **H** (`vectorscan-012` + `simdjson-037` + `vectorscan-065`). Gain over A 1.62-12x, B 0.88-4.2x, C 1.16-2.4x, D 1.30-2.1x, E 1.15-1.31x, F 1.22-2.8x, G 1.13-1.39x. Slower than B in "e and E, every 60" (compiled with AVX-512).
  - On a processor without AVX2: **B** (`haproxy-086`). Gain over A 1.87-2.8x, C 0.57-1.26x, F 0.67-1.44x. Slower than C in "one value, every 3000" (compiled for plain x86-64), F in "one value, every 3000" (compiled for plain x86-64).
    - If the class has more than two values, or two that differ in more than one bit: **C** (`simdjson-037`). Gain over A 1.49-5.0x, F 1.10-1.18x.
      - If the processor has no instruction for small tables in a register (SSSE3): **A**.
- shape: a class with structure (digits, letters, a few signs): **G** (`vectorscan-065`). Gain over A 1.36-8.6x, C 0.93-1.71x, D 0.98-1.56x, E 0.87-0.96x, F 1.04-2.0x, H 0.88-0.97x. Slower than E in "digits, every 3000" (compiled with AVX-512), H in "digits, every 3000" (compiled with AVX-512).
  - On a processor without AVX2: **C** (`simdjson-037`). Gain over A 1.47-5.0x, F 1.10-1.19x.
    - If the processor has no instruction for small tables in a register (SSSE3): **A**.
- shape: many values without any order: **G** (`vectorscan-065`). Gain over A 1.39-8.6x, F 1.04-2.1x, H 0.99-1.01x.
  - On a processor without AVX2: **F** (`vectorscan-065`). Gain over A 1.33-4.2x.
    - If the processor has no instruction for small tables in a register (SSSE3): **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `characters-of-a-set-in-16-bit-text` if the text has 16-bit units.
- See the path `end-of-a-name-in-source-text` for the end of a name, which mostly comes after a few bytes.
- See the path `next-of-a-few-special-bytes` if the class is a few fixed bytes and every one of them in the text is visited.
- See the path `rare-16-bit-characters-of-any-script` if the text has 16-bit characters.
- Each search started anew behind the last hit. If hits are frequent, keep the mask of all hits in the block instead.
- The last bytes of the text are done one by one.
