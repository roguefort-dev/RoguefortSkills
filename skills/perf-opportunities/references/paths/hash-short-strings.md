# Hash short strings

Problem: Hash a column of texts, most of them short, for a table in memory.

Search words: hash function, small string, short string, crc

## Versions

- **A**: a loop that mixes in one byte after the other
- **B**: the text is copied byte by byte into 16 bytes of zeros, which are hashed as two words
- **C** `xxhash-005`: two loads that may overlap, picked by the length; nothing is copied
- **D** `polars-037`: the whole record of 16 bytes, with its length and the zeros behind the text, is hashed as two words. Not if a short text does not stand inside a record of fixed size with zeros behind it.

## Go straight to

- size: some texts of at most 12 bytes: **D** (`polars-037`). Gain over A 2.7-8.0x, B 1.68-7.9x, C 1.19-4.8x.
  - If a short text does not stand inside a record of fixed size with zeros behind it: **C** (`xxhash-005`). Gain over A 1.61-2.8x, B 1.27-4.9x.
- size: all texts longer than 12 bytes: **C** (`xxhash-005`). Gain over A 3.5-3.8x, B 1.15-1.18x, D 1.02-1.04x.
- Anything else: **C** (`xxhash-005`), the best over all measured cases without special needs. Gain over A 1.61-3.8x.

## Notes

- D is right only if the bytes behind a short text are always zero, and if equal texts are always stored in the same way.
- A stored hash becomes worthless when the version changes.
- The hashes have no secret in them. Add one if strangers choose the texts.
- The branch on the length in C costs little if the lengths are all alike or sorted. In random order they are mispredicted, and C takes three to four times as long.
- Not exactly the same result: within the numbers of the hash: each version gives other ones.
