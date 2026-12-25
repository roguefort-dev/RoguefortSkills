# Equality of short texts

Problem: Test whether two texts are equal that are kept as 16-byte views: a length, then up to 12 bytes, or 4 bytes and a place in a buffer.

Search words: german string, inline prefix, short string, umbra

## Versions

- **A**: the lengths are compared, then the bytes
- **B** `croaring-054`: one XOR of the stored bytes, masked by the length
- **C** `duckdb-060`: length and first four bytes are compared as one word, then the rest
- **D** `datafusion-125`: all 16 bytes of the view are compared at once; the buffer only for long texts whose first word is equal

## Go straight to

- size: any: **D** (`datafusion-125`). Gain over A 1.28-8.1x, B 1.03-4.1x, C 0.97-3.9x.

## Notes

- See the path `order-of-short-texts` if the order is asked.
- See the path `equal-texts-in-an-arena` if the texts are not kept as views.
- See the path `strings-of-a-column-equal-to-a-text` if a whole column is compared with one text.
- The bytes behind a short text must be zero in every view, or equal texts look different.
