# Codes for symbols by their lengths

Problem: Number the codes of a prefix code: every symbol has a code length, and codes are given out by length and then by symbol.

Search words: huffman, canonical, deflate, bit length

## Versions

- **A**: one pass over all symbols for each possible length
- **B** `ffmpeg-026`: the lengths are counted, the first code of each length follows from the counts, and one pass hands the codes out
- **C**: the symbols with a length are sorted by length and number, then numbered in this order
- **D** `ffmpeg-026`: a list of the symbols with a length is made first, without a branch; lengths are counted and codes handed out along this list

## Go straight to

- hits: all symbols are used: **B** (`ffmpeg-026`). Gain over A 6.3-24x, C 4.7-13x, D 1.26-2.1x.
- hits: about 1 symbol in 10 is used: **D** (`ffmpeg-026`). Gain over A 2.7-25x, B 1.95-4.9x, C 0.94-2.9x.
- Anything else: **D** (`ffmpeg-026`), the best over all measured cases without special needs. Gain over A 2.7-25x.

## Notes

- See the path `codes-in-counting-order-turned-around` if each code is needed with its last bit first.
- See the path `table-of-a-prefix-code-made-for-each-block` if a table for decoding is wanted.
- See the path `short-codes-turned-around` if finished codes only have to be turned around.
- D needs room for one number for each symbol, used or not. With 19 symbols, of which about 1 in 10 is used, C and D are close.
- C as measured keeps length and symbol in one 32-bit number, with 24 bits for the symbol.
- Check a list of lengths from outside first: with too many short codes a code no longer fits into its length.
