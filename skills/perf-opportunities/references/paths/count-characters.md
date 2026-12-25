# Count characters

Problem: Count the characters of a text in valid UTF-8.

Search words: strlen, code point, popcount, continuation byte

## Versions

- **A**: a step from character to character by the length that the first byte tells
- **B** `polars-072`: counts the bytes that do not continue a character, in one counter of 64 bits
- **C** `polars-072`: the same with a counter of 8 bits for each block of 128 bytes
- **D** `polars-072`: the same with eight bytes in a word: shift, mask and count of bits
- **E** `duckdb-105`: if all bytes are ASCII the length is the answer, else the steps
- **F** `duckdb-105` + `polars-072`: the test for ASCII first, else the counter of 8 bits

## Go straight to

- size: about 12 bytes: **D** (`polars-072`). Gain over A 1.31-6.3x, B 1.08-2.1x, C 1.12-2.3x, E 0.86-6.5x, F 0.88-2.4x. Slower than E in "texts of about 12 bytes, ascii" (compiled for plain x86-64), F in "texts of about 12 bytes, ascii" (compiled for plain x86-64).
- size: about 100 bytes:
  - Compiled for plain x86-64: **C** (`polars-072`). Gain over A 6.1-20x, B 3.9-4.8x, D 1.04-1.19x, E 1.49-20x, F 1.10-1.96x.
  - Compiled with AVX-512 allowed: **D** (`polars-072`). Gain over A 4.7-29x, B 1.43-1.71x, C 1.10-1.19x, E 2.0-29x, F 1.23-2.8x.
- size: about a million bytes; hits: only ASCII: **E** (`duckdb-105`). Gain over A 32-53x, B 4.4-33x, C 1.39-1.61x, D 1.59-3.6x, F 1.00x.
- size: about a million bytes; hits: some or all characters are longer: **C** (`polars-072`). Gain over A 24-149x, B 3.1-20x, D 1.14-2.2x, E 24-150x, F 0.99-1.00x.
- Anything else: **D** (`polars-072`), the best over all measured cases without special needs. Gain over A 1.31-131x.

## Notes

- See the path `place-of-the-nth-character` if the position of a certain character is wanted.
- See the path `first-characters-of-each-text` if the first characters are wanted as a text.
- With bytes that are not valid UTF-8 the versions give different numbers, and A can step past the end of the text.
- The block in C must be shorter than 256 bytes, or the small counter wraps around.
- The sum over all blocks or words needs 64 bits if a text can have 4 GB or more.
