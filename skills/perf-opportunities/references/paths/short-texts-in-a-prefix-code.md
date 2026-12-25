# Short texts in a prefix code

Problem: Decode short texts in a fixed prefix code (as in the headers of HTTP/2), whose codes have 5 to about 16 bits.

Search words: hpack, huffman, dfa

## Versions

- **A**: a tree, with one step down for each bit
- **B** `ffmpeg-258`: a table for each level of 8 bits; an entry holds a character or the next table
- **C** `ffmpeg-258` + `ffmpeg-265`: one table over the next 9 bits; longer codes are found by the first code of each length
- **D** `ffmpeg-258` + `ffmpeg-265`: the same with 11 bits
- **E** `ffmpeg-258` + `ffmpeg-265`: the same with 13 bits
- **F** `zstd-125`: one table over 11 bits, whose entries hold up to two characters
- **G** `h2o-009`: a table of states: each step takes 4 bits and gives the next state and at most one character
- **H** `h2o-009`: the same with 8 bits in each step and up to two characters. Takes more memory.

## Go straight to

- size: any: **H** (`h2o-009`). Gain over A 2.2-5.5x, B 1.38-3.3x, C 1.15-2.8x, D 1.13-2.8x, E 1.06-2.7x, F 1.09-2.7x, G 1.65-2.7x.
  - If memory is tight: **F** (`zstd-125`). Gain over A 1.60-3.4x, B 1.05-1.80x, C 1.01-1.27x, D 0.98-1.28x, E 0.93-1.28x, G 0.92-1.54x.
- use: the tables must be small (fewest KB): **C** (`ffmpeg-258` + `ffmpeg-265`). Gain over A 1.99x, B 15x, D 4.0x, E 16x, F 8.0x, G 16x, H 383x.

## Notes

- See the path `next-symbol-of-a-prefix-code` for codes of up to 11 bits that change from block to block.
- See the path `long-text-in-a-prefix-code` if the texts are long.
- H needs a few hundred kilobytes of tables. What they push out of the cache in a larger program was not timed; if the rest of the program needs the cache, take F.
- All versions must refuse a wrong end: more than 7 bits left over, or left-over bits that are not all ones.
- Versions that write two characters at once need room for them before each step.
