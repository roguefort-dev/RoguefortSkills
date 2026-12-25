# Set bits in part

Problem: Count the set bits in a part of a bitmap.

Search words: rank, popcount, bit range

## Versions

- **A**: bit by bit
- **B**: a table with the number of set bits for each byte
- **C**: the bit count instruction for whole words; the first and the last word are cut with a mask
- **D** `croaring-007`: if the part is larger than half, the rest is counted and subtracted from the total. Not if the exact number of all set bits is not known.
- **E** `rocksdb-088`: a table says how many bits are set before each group of 8 words; only the words at both ends are counted. Not if bits change between most of the questions.

## Go straight to

- size: a part of about 100 bits, or a bitmap of about 1,000 bits: **C**. Gain over A 6.9-47x, B 1.13-3.5x, D 1.10-1.41x, E 1.35-3.5x.
- size: a bitmap of 65,000 bits or more, half of it counted: **E** (`rocksdb-088`). Gain over B 27-22451x, C 1.40-2090x, D 1.56-2107x.
  - If bits change between most of the questions: **C**. Gain over B 3.9-35x, D 1.01-1.11x.
- size: a bitmap of 65,000 bits or more, all but 200 bits counted: **D** (`croaring-007`). Gain over B 123-123613x, C 3.9-15039x, E 1.17-1.74x.
  - If the exact number of all set bits is not known: **E** (`rocksdb-088`). Gain over B 98-70839x, C 3.3-8887x.
    - If bits change between most of the questions: **C**. Gain over B 4.0-44x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 6.9-47x.

## Notes

- See the path `ones-in-a-bitmap` if the whole bitmap is counted.
- E needs 4 bytes for each 64 bytes of the bitmap, and all counts behind a changed bit must be renewed.
- An empty part and a part that ends with the bitmap must not read a word behind the end.
- A build for plain x86-64 has no bit count instruction; the compiler counts with shifts and additions there.
