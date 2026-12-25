# Column in 16 bit units

Problem: Turn a place in a line of UTF-8 (in bytes) into a column counted in 16-bit units.

Search words: utf-16, source position, language server, ascii

## Versions

- **A**: a table for every line with an entry for each byte. Takes more memory.
- **B** `esbuild-037`: a table only for lines with other than ASCII bytes; for the rest the place is the column. Takes more memory.
- **C** `esbuild-037`: a table for each line that begins at its first byte outside ASCII. Takes more memory.
- **D** `duckdb-105`: a flag for each line says "only ASCII"; in other lines the units are counted for each question
- **E**: nothing is kept: the units are counted from the start of the line in a loop that the compiler turns into vectors
- **F** `sqlite-111`: nothing is kept: counted from the start, 8 bytes at a time while they are ASCII

## Go straight to

- use: tables made too, a question for one line in ten; shape: ASCII, a rare line with others: **F** (`sqlite-111`). Gain over A 110-312x, B 3.2-14x, C 12-43x, D 2.8-7.4x, E 0.79-2.2x. Slower than E in "lines of 300, 2% with a few others, made too, 200 questions" (compiled with AVX-512).
- use: tables made too, a question for one line in ten; shape: most lines with other characters: **E**. Gain over A 56-172x, B 36-98x, C 33-81x, D 2.2-4.4x, F 1.24-1.66x.
- use: tables made too, about 10 questions for each line; shape: ASCII, a rare line with others: **D** (`duckdb-105`). Gain over A 8.5-26x, B 1.00-1.26x, C 1.77-3.9x, E 6.4-18x, F 6.0-11x.
- use: tables made too, about 10 questions for each line; shape: most lines with other characters: **C** (`esbuild-037`). Gain over A 0.99-1.63x, B 1.01-1.17x, D 0.77-1.41x, E 0.99-2.1x, F 1.59-3.4x. Slower than D in "lines of 300, 60% with a few others, made too, 20000 questions" (compiled with AVX-512).
  - If memory is tight: **D** (`duckdb-105`). Gain over E 1.15-1.50x, F 1.42-2.4x.
- use: the tables are there already; shape: ASCII, a rare line with others: **B** (`esbuild-037`). Gain over A 1.44-2.5x, C 1.00-1.03x, D 1.00-1.88x.
  - If memory is tight: **D** (`duckdb-105`).
- use: the tables are there already; shape: most lines with other characters: **A**. Gain over B 2.1-3.2x, C 2.3-3.2x, D 8.6-16x.
  - If memory is tight: **D** (`duckdb-105`).
- Anything else: **D** (`duckdb-105`), the best over all measured cases without special needs. Gain over A 0.06-47x. Slower than A in "lines of 300, 60% mostly others, questions only" (compiled for plain x86-64).

## Notes

- See the path `place-of-the-nth-character` if the other way is wanted: from a count of characters to the byte.
- See the path `clusters-of-a-text` if the characters that a user sees are counted.
- See the path `validate-mostly-plain-text` if the text is only tested for valid UTF-8.
- The table of A takes four bytes for every byte of the text; B and D take next to nothing for plain text, but in lines with other characters the tables of B and C are as large.
- The place must be the start of a character.
