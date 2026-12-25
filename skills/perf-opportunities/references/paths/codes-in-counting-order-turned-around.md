# Codes in counting order turned around

Problem: Make the codes of a prefix code from a list of lengths, with each code turned around so that its last bit comes first.

Search words: huffman, canonical, bit reversal, deflate

## Versions

- **A**: a counter for each length is kept in turned form; to add one, the carry runs down from the top bit
- **B** `brotli-035` + `liquiddsp-026`: the counters count upwards as usual, and each code is turned with a table of 256 entries
- **C** `brotli-035` + `highway-024`: the same with a table of 16 entries
- **D** `brotli-035` + `volk-001`: the same with swaps of smaller and smaller groups of bits

## Go straight to

- size: any:
  - Compiled for plain x86-64: **B** (`brotli-035` + `liquiddsp-026`). Gain over A 1.63-3.3x, C 1.34-1.46x, D 1.23-1.30x.
  - Compiled with AVX-512 allowed: **D** (`brotli-035` + `volk-001`). Gain over A 1.69-4.1x, B 1.12-1.13x, C 1.41-1.59x.

## Notes

- See the path `short-codes-turned-around` if the codes exist already.
- See the path `table-of-a-prefix-code-made-for-each-block` if the look-up table is filled with the codes.
- See the path `codes-for-symbols-by-their-lengths` if the codes are wanted as they are, not turned around.
- A list of lengths from outside must be checked first: too many short codes let a counter run over its length.
