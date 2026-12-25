# Edit distance of short texts

Problem: Compute the edit distance (insert, delete, replace) of two short texts, byte by byte.

Search words: levenshtein, bit-parallel, myers, common prefix

## Versions

- **A**: the full table of distances is filled
- **B**: only one row of the table is kept
- **C**: equal bytes at both ends are cut off first, then one row
- **D** `datafusion-085`: a column of the table is held as bits in two 64-bit words; for each byte value the places in the shorter text are marked, and all 256 marks are cleared for each pair. Not if both texts can be longer than 64 bytes, or the constant one.
- **E** `datafusion-085`: the same, but only the marks that were used are cleared. Not if both texts can be longer than 64 bytes, or the constant one.
- **F** `datafusion-085`: equal ends are cut off first, then as E. Not if both texts can be longer than 64 bytes, or the constant one.
- **G** `datafusion-085` + `duckdb-096`: the marks of a constant text are made once, before the loop over the column. Not if both texts can be longer than 64 bytes, or the constant one.

## Go straight to

- use: pairs of texts; size: up to 5 bytes: **E** (`datafusion-085`). Gain over A 3.3-3.6x, B 1.39-1.61x, C 1.29-1.70x, D 1.39-1.57x, F 1.11-1.21x.
  - If both texts can be longer than 64 bytes, or the constant one: **C**. Gain over A 2.1-2.6x, B 0.95-1.16x.
- use: pairs of texts; size: 12 to 60 bytes: **F** (`datafusion-085`). Gain over A 6.3-43x, B 2.2-22x, C 1.27-22x, D 0.93-1.90x, E 0.97-2.1x.
  - If both texts can be longer than 64 bytes, or the constant one: **C**. Gain over A 0.87-11x, B 0.99-5.5x. Slower than A in "pairs of up to 60 bytes, random" (compiled with AVX-512).
- use: one constant text of up to 60 bytes against a column: **G** (`datafusion-085` + `duckdb-096`). Gain over B 2.4-29x, C 2.5-30x, D 1.25-2.8x, E 1.33-1.81x.
  - If both texts can be longer than 64 bytes, or the constant one: **B**. Gain over C 0.99-1.06x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 0.87-11x. Slower than A in "pairs of up to 60 bytes, random" (compiled with AVX-512).

## Notes

- See the path `changed-lines-of-two-texts` if the list of changes is wanted, line by line.
- In D to F the shorter text must have at most 64 bytes, in G the constant 1 to 64: treat an empty constant apart.
- Bytes are compared, not characters: a changed character that is not ASCII can count more than once.
- In B and C the compiler may make a branch of the minimum; for texts with nothing in common it is often guessed wrong, and then neither is faster than A from about 30 bytes on. It helped to take the left cell last in the minimum.
