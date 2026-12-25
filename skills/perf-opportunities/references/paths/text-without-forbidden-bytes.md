# Text without forbidden bytes

Problem: Find the first control character (below 32, or 127) in a text, or tell that there is none.

Search words: swar, sse2

## Versions

- **A**: two comparisons for each byte
- **B** `sqlite-100`: a table with 256 entries is asked for each byte
- **C** `haproxy-086`: 8 bytes are tested in one word; after a hit and at the end the bytes are tested one by one
- **D** `haproxy-086` + `memchr-022`: 8 bytes in one word; the place is taken from the lowest mark, and the last word overlaps the one before
- **E** `memchr-022`: 16 bytes at a time; the last 16 bytes overlap
- **F** `memchr-022` + `postgresql-126`: as E, with one branch for each 32 bytes
- **G** `memchr-022` + `memchr-021`: as E, with one branch for each 64 bytes

## Go straight to

- size: 8 to 120 bytes: **E** (`memchr-022`). Gain over A 4.4-9.3x, B 3.5-9.2x, C 2.5-3.8x, D 1.54-3.1x, F 0.98-1.24x, G 1.10-1.38x.
- size: about 2,000 bytes:
  - Compiled for plain x86-64: **G** (`memchr-022` + `memchr-021`). Gain over A 12x, B 8.3x, C 3.0x, D 2.7x, E 1.17x, F 1.12x.
  - Compiled with AVX-512 allowed: **E** (`memchr-022`). Gain over A 12x, B 6.2x, C 2.2x, D 2.1x, F 1.10x, G 1.16x.
- Anything else: **E** (`memchr-022`), the best over all measured cases without special needs. Gain over A 4.4-12x.

## Notes

- See the path `end-of-header-value` if the end of the text must be found in the same pass.
- See the path `end-of-a-name-in-source-text` if the search ends at the first character that does not belong to a name.
- Texts below 16 bytes went through the 8-byte way in E to G, and those below 8 bytes byte by byte.
- The short formula for marks in a word is right for the lowest mark only. The exact formula took about the same time here.
- Measured with clean texts, and up to 120 bytes also with 1 text in 10 that has a bad byte.
- The tab counts as forbidden here. If it is allowed, take it out of the mask.
