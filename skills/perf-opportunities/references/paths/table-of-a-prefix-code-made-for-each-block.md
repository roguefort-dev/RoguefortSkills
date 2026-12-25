# Table of a prefix code made for each block

Problem: Make the look-up table of a prefix code from the lengths of its codes; the next bits of the input, lowest first, are the index.

Search words: huffman, canonical, bit reversal, deflate

## Versions

- **A**: one pass over all symbols for each length; each code fills its places in the table with a stride
- **B** `ffmpeg-026`: the lengths are counted, so one pass hands out all codes; each code fills its places with a stride
- **C** `ffmpeg-026` + `libdeflate-022`: the symbols are put in order of length by counting; each code is stored once, and the finished part of the table is copied behind itself whenever the length grows by one. Not if a code may leave some bit patterns without a symbol.
- **D** `ffmpeg-026` + `libdeflate-022`: the same, with the bits of the code already in reversed order and counted up that way. Not if a code may leave some bit patterns without a symbol.

## Go straight to

- size: table of 9 bits; shape: all codes nearly as long as the index: **B** (`ffmpeg-026`). Gain over A 1.13-1.25x, C 1.03-1.21x, D 1.28-1.50x.
- size: table of 9 bits; shape: codes of many lengths, or few codes: **C** (`ffmpeg-026` + `libdeflate-022`). Gain over A 1.22-1.91x, B 1.05-1.70x, D 0.99-1.18x.
  - If a code may leave some bit patterns without a symbol: **B** (`ffmpeg-026`). Gain over A 0.89-1.39x. Slower than A in "long tails, table of 9 bits" (compiled for plain x86-64).
- size: table of 11 bits or more: **C** (`ffmpeg-026` + `libdeflate-022`). Gain over A 1.71-16x, B 1.21-16x, D 0.99-1.27x.
  - If a code may leave some bit patterns without a symbol: **B** (`ffmpeg-026`). Gain over A 0.93-1.42x.
- Anything else: **B** (`ffmpeg-026`), the best over all measured cases without special needs. Gain over A 0.89-1.42x. Slower than A in "long tails, table of 9 bits" (compiled for plain x86-64).

## Notes

- See the path `codes-in-counting-order-turned-around` if only the codes are wanted, not the table.
- See the path `next-symbol-of-a-prefix-code` for the decoding itself.
- See the path `short-codes-turned-around` if a list of finished codes only has to be turned around, as for an encoder.
- See the path `codes-for-symbols-by-their-lengths` if only the codes are wanted, not turned around.
- C and D leave old entries behind where a code is not complete: refuse such a code before, or clear the table.
- Second tables for codes longer than the index are not part of this page.
