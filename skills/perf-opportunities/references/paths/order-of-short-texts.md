# Order of short texts

Problem: Order texts that are kept as 16-byte views: a length, then up to 12 bytes, or 4 bytes and a place in a buffer.

Search words: string view, byte swap, german string

## Versions

- **A**: the bytes of both texts are found and compared, then the lengths
- **B** `duckdb-060`: the first four bytes are compared as one number, all bytes only if they are equal
- **C** `croaring-054`: one XOR of the stored bytes, masked by the length; the lowest set bit names the first difference
- **D** `datafusion-125`: the 12 bytes and the length become one number of 128 bits, first byte on top
- **E** `datafusion-125`: these numbers are made once for the whole column, then sorted. Not if some texts are longer than 12 bytes.

## Go straight to

- use: single comparisons: **D** (`datafusion-125`). Gain over A 1.57-3.6x, B 1.07-3.7x, C 1.19-3.0x.
- use: a sort; shape: texts of up to 12 bytes that differ in the first 4: **E** (`datafusion-125`). Gain over A 3.7-4.3x, B 1.26-1.48x, C 3.7-4.0x, D 1.96-2.3x.
  - If some texts are longer than 12 bytes: **B** (`duckdb-060`). Gain over A 2.9x, C 2.7-2.9x, D 1.55-1.57x.
- use: a sort; shape: texts of up to 12 bytes with the same first 4: **E** (`datafusion-125`). Gain over A 4.3-5.1x, B 4.4-5.3x, C 3.7-4.0x, D 1.91-2.3x.
  - If some texts are longer than 12 bytes: **D** (`datafusion-125`). Gain over A 2.2-2.3x, B 2.3x, C 1.74-1.91x.
- use: a sort; shape: half of the texts longer than 12 bytes: **B** (`duckdb-060`). Gain over A 3.9-4.0x, C 2.4-2.5x, D 2.2-2.4x, E 2.2-2.4x.
- Anything else: **D** (`datafusion-125`), the best over all measured cases without special needs. Gain over A 1.57-3.6x.

## Notes

- See the path `equality-of-short-texts` if only equal or not equal is asked.
- See the path `short-texts-into-fixed-slots` if the views have to be made from the texts.
- The unused bytes behind a short text must be zero for all versions but A.
