# Numbers of variable width

Problem: Read a stream of whole numbers that are mostly small and are stored in as few bytes as they need.

Search words: varint, leb128, stream vbyte, group varint, continuation

## Versions

- **A**: groups of seven bits with a "more follows" bit, read byte by byte in a loop
- **B**: every number takes 4 bytes. Not if the format is given as groups of seven bits. Takes more memory.
- **C** `sqlite-112` + `kafka-085`: groups of seven bits; one byte is tested first, and the loop is written out
- **D** `netty-103`: groups of seven bits; 4 bytes are loaded at once, the end is found from the trailing zeros, and the groups are moved together with shifts
- **E** `netty-103`: the same with 8 bytes, and a bit extract instruction moves the groups together. Needs BMI2.
- **F**: the lowest two bits of the first byte tell the width: 1, 2, 4 or 5 bytes; a branch for each width. Not if the format is given as groups of seven bits.
- **G**: the same format, but mask and shift come from small tables, without a branch. Not if the format is given as groups of seven bits.
- **H** `redis-065`: the highest bits of the first byte tell the width: 1, 2 or 5 bytes. Not if the format is given as groups of seven bits.
- **I**: the number of leading ones in the first byte gives the number of bytes behind it, which are read one by one. Not if the format is given as groups of seven bits.
- **J** `scylladb-107`: the same format, but the bytes behind the first one are loaded at once and shifted. Not if the format is given as groups of seven bits.

## Go straight to

- size: nearly all numbers fit into one byte: **B**. Gain over A 4.3-33x, C 3.2-27x, D 20-70x, E 15-69x, F 4.7-49x, G 15-65x, H 3.3-26x, I 14-65x, J 4.6-31x.
  - If the format is given as groups of seven bits: **C** (`sqlite-112` + `kafka-085`). Gain over A 1.00-2.3x, D 2.5-8.0x, E 2.2-8.0x.
- size: numbers of one to five bytes, mixed: **B**. Gain over A 24-148x, C 22-136x, D 21-94x, E 15-68x, F 28-144x, G 15-64x, H 18-85x, I 31-153x, J 19-79x.
  - If the format is given as groups of seven bits: **E** (`netty-103`). Gain over A 1.40-2.4x, C 1.29-2.2x, D 1.01-1.57x.
    - On a processor without BMI2: **D** (`netty-103`). Gain over A 1.09-1.65x, C 1.04-1.55x.
- Anything else: **C** (`sqlite-112` + `kafka-085`), the best over all measured cases without special needs. Gain over A 1.00-2.3x.

## Notes

- See the path `numbers-written-in-variable-width` if the numbers are written.
- See the path `records-behind-their-lengths` if each number is the length of a record that follows it.
- D, E, G and J read up to 8 bytes at once, so there must be readable bytes behind the end of the stream.
- No version tests for broken input. A number that never ends must be refused if the stream comes from strangers.
- The numbers have at most 32 bits here. D reads at most 5 bytes and E at most 8, so longer numbers need a further step.
