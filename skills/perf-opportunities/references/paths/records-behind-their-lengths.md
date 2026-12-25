# Records behind their lengths

Problem: Walk through records that follow each other, each behind its own length, which is stored in as few bytes as it needs.

Search words: length prefix, varint, protobuf

## Versions

- **A**: groups of seven bits with a "more follows" bit, read byte by byte in a loop
- **B**: every length takes 4 bytes. Not if the format of the lengths is given as groups of seven bits.
- **C** `sqlite-112` + `kafka-085`: groups of seven bits; one byte is tested first, and the loop is written out
- **D** `netty-103`: groups of seven bits; 4 bytes are loaded at once, the end is found from the trailing zeros, and the groups are moved together with shifts
- **E** `netty-103`: the same with 8 bytes, and a bit extract instruction moves the groups together. Needs BMI2.
- **F**: the lowest two bits of the first byte tell the width: 1, 2, 4 or 5 bytes; a branch for each width. Not if the format of the lengths is given as groups of seven bits.
- **G**: the same format, but mask and shift come from small tables, without a branch. Not if the format of the lengths is given as groups of seven bits.
- **H** `redis-065`: the highest bits of the first byte tell the width: 1, 2 or 5 bytes. Not if the format of the lengths is given as groups of seven bits.
- **I**: the number of leading ones in the first byte gives the number of bytes behind it, which are read one by one. Not if the format of the lengths is given as groups of seven bits.
- **J** `scylladb-107`: the same format, but the bytes behind the first one are loaded at once and shifted. Not if the format of the lengths is given as groups of seven bits.

## Go straight to

- size: records of up to about 30 bytes: **C** (`sqlite-112` + `kafka-085`). Gain over A 1.55-1.69x, B 1.05-1.15x, D 3.7-5.7x, E 2.3-2.6x, F 1.40-1.58x, G 2.5-2.7x, H 0.99-1.00x, I 2.3-2.4x, J 1.04-1.17x.
- size: records of up to about 200 bytes: **B**. Gain over A 1.45-1.66x, C 1.37-1.46x, D 1.91-2.2x, E 1.10-1.38x, F 1.72-2.4x, G 1.19-1.45x, H 1.16-1.38x, I 1.63-1.88x, J 1.34-1.50x.
  - If the format of the lengths is given as groups of seven bits: **E** (`netty-103`). Gain over A 1.20-1.32x, C 1.06-1.24x, D 1.38-2.0x.
    - On a processor without BMI2:
      - Compiled for plain x86-64: **C** (`sqlite-112` + `kafka-085`). Gain over A 1.14x, D 1.31x.
      - Compiled with AVX-512 allowed: **A**. Gain over C 0.94x, D 1.52x.
- size: small records with a few of thousands of bytes: **J** (`scylladb-107`). Gain over A 1.56-2.8x, B 1.55-2.6x, C 1.26-2.3x, D 2.1-4.6x, E 1.57-3.0x, F 1.51-2.4x, G 1.81-3.2x, H 1.30-2.5x, I 1.77-2.9x.
  - If the format of the lengths is given as groups of seven bits: **C** (`sqlite-112` + `kafka-085`). Gain over A 1.22-1.24x, D 1.65-2.0x, E 1.25-1.32x.
- Anything else: **C** (`sqlite-112` + `kafka-085`), the best over all measured cases without special needs. Gain over A 1.06-1.69x.

## Notes

- See the path `numbers-written-in-variable-width` if the lengths are written.
- See the path `numbers-of-variable-width` if the numbers follow each other without records between them.
- See the path `record-behind-a-length-in-seven-bit-groups` if the records are written.
- Test each length against the end of the buffer if the records come from strangers. No version does it here.
- The lengths have at most 32 bits here. D, E, G and J read up to 8 bytes at once, so there must be readable bytes behind the last length.
