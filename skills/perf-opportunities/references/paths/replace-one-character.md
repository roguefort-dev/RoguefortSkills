# Replace one character

Problem: Replace one byte value by another in a column of texts that lies in one block of bytes.

Search words: swar, memchr, memcpy

## Versions

- **A**: each row is copied byte by byte, with a test for each
- **B** `duckdb-115`: in each row the next match is searched 16 bytes at a time, and the stretch before it is copied
- **C** `polars-077`: the whole block is copied; only if the two values differ, the matches are then searched 16 bytes at a time and overwritten
- **D** `polars-077`: the whole block is copied; only if the two values differ, a plain loop then writes each byte again, replaced or not
- **E** `haproxy-086`: 8 bytes at a time in an ordinary word: the matches are marked by arithmetic and changed with a XOR
- **F** `polars-077`: one plain loop that copies and replaces at once; the compiler turns it into vectors

## Go straight to

- hits: some bytes match, or none; use: the new value is another one: **F** (`polars-077`). Gain over A 8.2-49x, B 2.2-182x, C 1.20-69x, D 1.06-1.46x, E 0.90-3.2x.
- use: the new value is the old one: **D** (`polars-077`). Gain over A 12-48x, B 6.1-64x, C 1.00-1.03x, E 1.15-5.6x, F 1.02-1.79x.
- Anything else: **F** (`polars-077`), the best over all measured cases without special needs. Gain over A 8.2-49x.

## Notes

- See the path `text-column-in-one-piece` if letters change case.
- See the path `copy-text-with-rare-escapes` if two bytes become one, so that the length changes.
- See the path `first-byte-of-a-class` if the places of several bytes are wanted and nothing is replaced.
- See the path `wide-letter-found-by-one-byte` if one letter is looked for in a text with 16 bits for each.
- The compiler makes vectors out of the loop only if the target has room for all bytes before the loop, so nothing in it can grow.
- In UTF-8 this is right only for characters below 128. Longer ones need the length to stay the same, too.
- Test first whether the old and the new value are the same: then a plain copy is enough. Only C and D have this test here, and it can stand before each of the others.
