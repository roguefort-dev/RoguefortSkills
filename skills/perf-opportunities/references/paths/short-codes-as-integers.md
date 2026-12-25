# Short codes as integers

Problem: Give each text of a column of short codes its number from a table that holds all codes.

Search words: perfect hash, dictionary, airport

## Versions

- **A**: the bytes of the text are hashed, then length and bytes are compared
- **B** `polars-037`: texts of up to 15 bytes are loaded with their length as one key of 16 bytes, which is hashed and compared whole
- **C** `velox-004`: texts of up to 7 bytes become one 64-bit number; each length has a range of its own, so that the numbers are dense
- **D** `velox-004`: texts of up to 7 bytes become one 64-bit number with the length in the top byte
- **E** `velox-004` + `duckdb-001`: the dense number of a text of 1 or 2 bytes is the place in an array

## Go straight to

- size: all codes have 1 or 2 bytes: **E** (`velox-004` + `duckdb-001`). Gain over A 4.9-6.5x, B 3.5-6.2x, C 3.2-5.1x, D 2.9-4.5x.
- size: most codes have up to 7 bytes: **D** (`velox-004`). Gain over A 1.18-2.4x, B 0.98-1.42x, C 1.03-1.23x.
- Anything else: **D** (`velox-004`), the best over all measured cases without special needs. Gain over A 1.18-2.4x.

## Notes

- All versions load 8 bytes at once, B 16, so that many bytes behind the last text must be readable.
- Texts that are too long for the number take the way of A. E must send texts of more than 2 bytes there as well, before it uses the number as a place.
- Every text was in the table. For one that may be missing, the search needs an end at an empty place, and E needs a mark for empty places.
- The hash is a cheap one without a secret: strangers who choose the codes can make them collide.
