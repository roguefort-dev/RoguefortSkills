# Place of the nth character

Problem: Find the byte position of the n-th character of a UTF-8 text.

Search words: substring, popcount, continuation byte

## Versions

- **A** `datafusion-044`: from character to character, by the length in the first byte, until the wanted one
- **B** `datafusion-044`: the same, but blocks of plain ASCII are jumped over
- **C** `datafusion-044` + `sqlite-111`: the same with 8 bytes tested in one register
- **D** `duckdb-105`: each call tests whether the whole text is ASCII; then the position is the number itself
- **E** `duckdb-105`: a flag of the column says "only ASCII"; then the position is the number itself. Not if the column has no flag that says whether it is pure ASCII.
- **F**: the place is guessed from the average size of a character, the start bytes up to there are counted, then some steps back or on
- **G** `polars-072`: start bytes are counted 32 at a time up to the block with the wanted one. Needs AVX2. Needs BMI2.

## Go straight to

- shape: pure ASCII: **E** (`duckdb-105`). Gain over A 7.5-1914x, B 3.2-205x, C 3.5-367x, D 3.5-112x, F 7.2-749x, G 3.0-53x.
  - If the column has no flag that says whether it is pure ASCII: **G** (`polars-072`). Gain over A 2.2-36x, B 0.87-3.9x, C 1.04-6.9x, D 1.01-2.2x, F 2.0-15x. Slower than B in "ASCII, 40 bytes: ns per text" (compiled with AVX-512).
    - On a processor without AVX2: **D** (`duckdb-105`). Gain over A 2.1-11x, B 0.91-1.80x, C 1.00-3.1x, F 2.6-6.7x.
- shape: other characters in the text; size: about 40 bytes: **G** (`polars-072`). Gain over A 1.26-2.5x, B 1.27-3.4x, C 1.20-3.1x, D 1.85-3.3x, E 0.78-2.5x, F 1.73-3.6x. Slower than E in "1 of 100 characters with two bytes, 40 bytes: ns per text" (compiled for plain x86-64).
  - On a processor without AVX2: **E** (`duckdb-105`). Gain over A 0.97-2.1x, B 1.42-2.3x, C 1.27-1.97x, D 1.33-2.4x, F 0.99-4.1x.
    - If the column has no flag that says whether it is pure ASCII: **A** (`datafusion-044`). Gain over B 0.78-2.3x, C 0.71-1.47x, D 1.10-1.81x, F 0.99-2.3x. Slower than B in "1 of 100 characters with two bytes, 40 bytes: ns per text" (compiled for plain x86-64), C in "1 of 100 characters with two bytes, 40 bytes: ns per text" (compiled for plain x86-64).
- shape: about 1 character in 100 is not ASCII; size: hundreds of bytes or more: **G** (`polars-072`). Gain over A 15-38x, B 5.1-15x, C 5.0-14x, D 16-36x, E 14-34x, F 2.8-31x.
  - On a processor without AVX2: **B** (`datafusion-044`). Gain over A 1.75-2.8x, C 0.95-0.96x, D 1.71-3.1x, E 1.77-2.8x, F 2.1-2.2x.
- shape: 1 character in 8 or more is not ASCII, evenly or in passages; size: hundreds of bytes or more: **G** (`polars-072`). Gain over A 12-60x, B 11-85x, C 11-71x, D 13-61x, E 11-59x, F 3.2-48x.
  - On a processor without AVX2: **A** (`datafusion-044`). Gain over B 0.82-2.4x, C 0.88-1.50x, D 1.01-1.10x, E 0.94-1.06x, F 0.57-2.3x. Slower than B in "plain and other passages, 20000 bytes: ns per text" (compiled for plain x86-64), C in "plain and other passages, 20000 bytes: ns per text" (compiled for plain x86-64), F in "1 of 8 characters with two bytes, 400 bytes: ns per text" (compiled for plain x86-64).
- Anything else: **F**, the best over all measured cases without special needs. Gain over A 0.43-17x. Slower than A in "plain and other passages, 20000 bytes: ns per text" (compiled for plain x86-64).

## Notes

- See the path `first-characters-of-each-text` if the first n characters are wanted as a text.
- See the path `column-in-16-bit-units` if the byte is known and the count of 16-bit units is wanted.
- See the path `clusters-of-a-text` if the characters that a user sees are counted.
- See the path `count-characters` if only the number of characters is wanted.
- See the path `display-width-of-a-text` if the columns on a terminal are wanted.
