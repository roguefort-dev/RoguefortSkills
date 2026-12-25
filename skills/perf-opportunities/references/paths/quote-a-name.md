# Quote a name

Problem: Put quotes around a text and double each quote inside it; every result gets memory of its own.

Search words: escape, csv, sql, two pass

## Versions

- **A**: one byte after the other is appended to a string that grows
- **B** `duckdb-084` + `duckdb-115`: the quotes are counted 16 at once, the exact size is allocated and cleared; without quotes the text is copied as a block, else byte by byte
- **C** `duckdb-084` + `duckdb-115`: the same without the clearing
- **D** `duckdb-084` + `duckdb-115` + `postgresql-125`: counted first; the stretches between two quotes are copied as blocks
- **E** `duckdb-115` + `postgresql-125`: room for the text without doubled quotes; the stretches between two quotes are appended as blocks, and the string grows if needed
- **F** `aeron-047`: room for twice the text; one pass writes each byte and a quote behind it, and steps one or two places ahead. Takes more memory.
- **G** `duckdb-115` + `simdjson-095`: room for twice the text; 16 bytes are stored as they are, and if one of them is a quote the next block starts behind it. Takes more memory.
- **H**: the replace function of the library, then the outer quotes

## Go straight to

- size: 3 to 30 bytes; hits: no quotes, or seldom one: **E** (`duckdb-115` + `postgresql-125`). Gain over A 2.8-3.1x, B 0.96-1.07x, C 0.97-1.09x, D 1.01-1.12x, F 0.87-1.01x, G 0.87-0.99x, H 1.71-1.73x. Slower than F in "3 to 30 bytes, one text in ten with a quote" (compiled for plain x86-64), G in "3 to 30 bytes, one text in ten with a quote" (compiled with AVX-512).
- size: 200 bytes or more; hits: no quotes, or seldom one: **G** (`duckdb-115` + `simdjson-095`). Gain over A 8.6-22x, B 1.08-3.3x, C 0.90-3.1x, D 1.15-2.5x, E 1.00-1.60x, F 2.6-12x, H 1.70-2.3x. Slower than C in "4096 bytes, no quotes" (compiled for plain x86-64).
  - If memory is tight: **E** (`duckdb-115` + `postgresql-125`). Gain over A 7.6-19x, B 0.75-2.5x, C 0.59-2.3x, D 1.03-2.2x, H 1.36-1.81x. Slower than B in "4096 bytes, no quotes" (compiled for plain x86-64), C in "4096 bytes, no quotes" (compiled for plain x86-64).
- hits: one byte in ten is a quote: **F** (`aeron-047`). Gain over A 3.0-4.8x, B 1.43-2.6x, C 1.45-2.8x, D 1.65-2.9x, E 2.3-2.8x, G 1.03-1.48x, H 3.7-4.5x.
  - If memory is tight: **B** (`duckdb-084` + `duckdb-115`). Gain over A 1.14-2.5x, C 0.99-1.09x, D 0.90-1.18x, E 0.88-1.61x, H 1.43-2.6x. Slower than D in "4096 bytes, one byte in ten a quote" (compiled for plain x86-64), E in "4096 bytes, one byte in ten a quote" (compiled for plain x86-64).
- Anything else: **E** (`duckdb-115` + `postgresql-125`), the best over all measured cases without special needs. Gain over A 1.28-19x.

## Notes

- See the path `quoted-length-of-a-text-column` if only the length of the quoted text is needed.
- See the path `unescape-into-a-new-text` for the way back, from the escaped text to the plain one.
- See the path `text-written-with-escapes` if the text is written as JSON.
- F and G leave about half of their memory unused. That does no harm if the result is soon written out; if it is kept, copy it to its exact size.
- G stores up to 16 bytes at once, so the memory needs a few bytes more than twice the text.
