# Short blocks with codes of up to 15 bits

Problem: Decode blocks of symbols in prefix codes of up to 15 bits, where each block brings its own code.

Search words: huffman, deflate, two-level, inflate

## Versions

- **A**: one table that is as wide as the longest code; the bit buffer is refilled, then the table is asked
- **B** `zlibng-014`: a first table of 9 bits; longer codes lead to a second one
- **C** `zlibng-014`: the same with a first table of 11 bits
- **D** `zlibng-014`: the same; the lengths of the codes decide between 9 and 11 bits
- **E** `zlibng-014` + `libdeflate-045`: as B, and the whole entry is subtracted from the count of bits, whose upper part may hold anything
- **F** `zlibng-021` + `zlibng-014` + `libdeflate-045`: as E, and the next table entry is loaded before the refill, from bits that are still there
- **G** `zlibng-021` + `libdeflate-045`: as F, but with one table as wide as the longest code

## Go straight to

- shape: a few symbols have very short codes and the rare ones long codes; size: blocks of 30,000 symbols or more: **F** (`zlibng-021` + `zlibng-014` + `libdeflate-045`). Gain over A 1.59-2.5x, B 1.34-1.44x, C 1.34-1.43x, D 1.34-1.45x, E 1.34-1.44x, G 1.45-2.1x.
- shape: a few symbols are frequent and all others come too, so that many codes are longer than 9 bits; size: blocks of 4,000 symbols or more: **G** (`zlibng-021` + `libdeflate-045`). Gain over A 1.30-1.44x, B 1.73-2.3x, C 1.31-1.44x, D 1.31-1.44x, E 1.74-2.4x, F 1.48-1.80x.
- shape: any other code, or blocks of about 300 symbols: **G** (`zlibng-021` + `libdeflate-045`). Gain over A 1.15-1.44x, B 1.16-1.45x, C 1.16-1.45x, D 1.17-1.45x, E 1.16-1.45x, F 0.99-1.01x.
- Anything else: **G** (`zlibng-021` + `libdeflate-045`), the best over all measured cases without special needs. Gain over A 1.10-1.44x.

## Notes

- See the path `long-text-in-a-prefix-code` if one code serves a long text.
- See the path `next-symbol-of-a-prefix-code` if codes have at most 11 bits.
- F and G always hold enough bits for one lookup when a round begins. Every path through the loop has to keep that so.
- No table is wider than the longest code of its block. That alone keeps the table of A small for most blocks.
- A code from outside must be tested before the tables are made, and the size of the second tables worked out from it; else a broken block writes behind them.
- All versions read a few bytes behind the end of the input.
