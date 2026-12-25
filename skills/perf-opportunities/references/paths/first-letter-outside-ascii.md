# First letter outside ascii

Problem: Find the first byte above 127 in a text that begins at any address.

Search words: movemask, utf-8, alignment

## Versions

- **A**: byte by byte up to an address that divides by 8, then 8 bytes at a time, then byte by byte for the rest
- **B**: one byte after the other
- **C** `memchr-022`: the first 8 bytes are loaded where the text begins, the next ones from the following border of 8, so the first two loads overlap; the rest byte by byte
- **D** `sqlite-111`: 8 bytes at a time from the beginning of the text, wherever that is; the rest byte by byte
- **E** `folly-060`: 8 bytes at a time from the beginning; the last 8 bytes are loaded so that they overlap the ones before; texts under 8 bytes go byte by byte
- **F** `folly-060`: the same, and texts under 8 bytes are read with two overlapping loads of 4 or 2 bytes
- **G** `ppsspp-104` + `folly-060`: 64 bytes are joined with OR and tested once; the rest as in E

## Go straight to

- size: texts of up to about 80 bytes: **F** (`folly-060`). Gain over A 2.4-3.4x, B 1.67-2.4x, C 1.15-2.5x, D 1.07-2.2x, E 1.01-1.37x, G 1.10-1.56x.
- size: thousands of bytes: **G** (`ppsspp-104` + `folly-060`). Gain over A 4.3-4.4x, B 18-19x, C 3.6-3.8x, D 4.1-4.8x, E 4.1-4.3x, F 4.1-4.3x.
- Anything else: **G** (`ppsspp-104` + `folly-060`), the best over all measured cases without special needs. Gain over A 1.83-4.4x.

## Notes

- The place inside the word is found by counting zero bits from the low end: right for little-endian loads only.
- No load may reach past the end of the text; the overlapping loads need a text at least as long as the load.
