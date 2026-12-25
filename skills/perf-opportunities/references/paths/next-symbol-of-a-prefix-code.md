# Next symbol of a prefix code

Problem: Decode the symbols of a prefix code (Huffman code) with codes of up to 11 bits.

Search words: bit reader

## Versions

- **A**: the code tree is followed bit by bit
- **B**: a table for 11 bits gives symbol and length; the bit buffer is filled byte by byte
- **C** `netty-164`: the same table, and a 64-bit buffer that is filled with one load of 8 bytes

## Go straight to

- size: any: **C** (`netty-164`). Gain over A 1.11-1.15x, B 1.11x.

## Notes

- See the path `table-of-a-prefix-code-made-for-each-block` for the making of the table.
- See the path `long-text-in-a-prefix-code` if a long text is decoded in one go.
- B reads up to two bytes behind the end of the input and C up to 8, so there must be readable bytes there.
