# Numbers written in variable width

Problem: Write a list of whole numbers that are mostly small in as few bytes as they need.

Search words: varint, leb128, streamvbyte, continuation

## Versions

- **A**: groups of seven bits with a "more follows" bit, written byte by byte in a loop
- **B**: every number takes 4 bytes. Not if the format is given as groups of seven bits. Takes more memory.
- **C** `kafka-085`: groups of seven bits; the loop is written out with a branch for each length
- **D** `kafka-085` + `folly-154`: the length comes from the leading zeros; a bit deposit instruction spreads the groups, and 8 bytes are stored at once. Needs BMI2.
- **E** `kafka-085` + `folly-154`: the same, but numbers of one byte have a branch of their own. Needs BMI2.
- **F** `tantivy-108`: a branch for each length; the bytes are put together in a register and stored once
- **G**: the lowest two bits of the first byte tell the width: 1, 2, 4 or 5 bytes. Not if the format is given as groups of seven bits.
- **H** `redis-065`: the highest bits of the first byte tell the width: 1, 2 or 5 bytes. Not if the format is given as groups of seven bits.
- **I** `scylladb-107`: the number of leading ones in the first byte gives the number of bytes behind it; all bytes are put together and stored once. Not if the format is given as groups of seven bits.

## Go straight to

- size: nearly all numbers fit into one byte: **B**. Gain over A 3.1-21x, C 1.64-21x, D 6.4-29x, E 1.89-26x, F 1.63-22x, G 1.78-20x, H 1.54-23x, I 8.3-34x.
  - If the format is given as groups of seven bits:
    - Compiled for plain x86-64: **E** (`kafka-085` + `folly-154`). Gain over A 0.81-1.63x, C 0.82-1.62x, D 1.12-4.0x, F 0.83-1.62x. Slower than A in "write mostly small n=4096" (compiled for plain x86-64), C in "write mostly small n=4096" (compiled for plain x86-64), F in "write mostly small n=4096" (compiled for plain x86-64).
      - On a processor without BMI2: **A**. Gain over C 0.98-1.02x, F 1.00-1.03x.
    - Compiled with AVX-512 allowed: **F** (`tantivy-108`). Gain over A 0.93-1.97x, C 0.92-1.19x, D 1.09-4.2x, E 1.05-1.98x.
- size: numbers of one to five bytes, mixed: **B**. Gain over A 21-133x, C 21-129x, D 6.3-30x, E 8.1-52x, F 21-133x, G 19-103x, H 17-79x, I 8.2-33x.
  - If the format is given as groups of seven bits: **D** (`kafka-085` + `folly-154`). Gain over A 2.8-5.2x, C 2.7-4.9x, E 1.16-1.89x, F 2.7-5.0x.
    - On a processor without BMI2: **A**. Gain over C 0.93-1.01x, F 0.94-1.04x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `records-behind-their-lengths` if records behind their lengths are read.
- See the path `numbers-of-a-source-map` if the bytes must be base-64 characters.
- See the path `numbers-of-variable-width` if the numbers are read.
- See the path `gap-marked-from-both-ends` if the number must fill a gap of a given size and be readable from its end too.
- "Same" means the same numbers after reading; the formats of B, G, H and I give other bytes.
- D, E, F and I store up to 8 bytes at once, so there must be room behind the last number.
- The numbers have at most 32 bits here. Longer ones need more branches in C and F and a second store in D, E and I.
