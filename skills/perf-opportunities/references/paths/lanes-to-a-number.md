# Lanes to a number

Problem: Turn the result of a vector compare, a byte of 0 or 255 for each lane, into a number that shows where the hits are.

Search words: movemask, trailing zeros, bitmask, nonzero, neon

## Versions

- **A**: the lanes are stored and collected one after the other
- **B** `simdjson-073`: each lane is masked with a bit of its own; neighbours are added in pairs three times
- **C** `highway-081`: a narrowing shift leaves four bits for each lane in one 64-bit number
- **D**: both halves as 64-bit words; the top bits are folded together by shifts and ORs
- **E**: the same folding in the vector register
- **F** `luajit-122`: both halves as 64-bit words, masked, then one multiplication brings the bits together
- **G** `hashbrown-044`: no packing: the compare result is used as two 64-bit words with a byte for each lane
- **H**: the instruction of x86 for it (movemask). Not on a processor without an instruction that collects the top bits of all lanes, such as NEON.

## Go straight to

- use: find the first hit: **C** (`highway-081`). Gain over A 2.7-4.5x, B 1.20-1.49x, D 1.34-2.7x, E 1.54-1.92x, F 1.35-1.51x, G 1.04-5.8x, H 0.96-1.04x.
- use: walk over all hits:
  - Compiled for plain x86-64: **C** (`highway-081`). Gain over A 1.04-5.7x, B 0.97-1.82x, D 1.00-3.0x, E 0.91-1.79x, F 0.88-1.67x, G 0.95-1.76x, H 0.87-1.05x. Slower than F in "all hits: one hit in a block on average" (compiled for plain x86-64), H in "all hits: one hit in a block on average" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **H**. Gain over A 2.1-6.9x, B 1.16-2.3x, C 1.03-1.19x, D 1.13-2.2x, E 1.18-2.3x, F 1.06-1.73x, G 1.11-1.47x.
    - On a processor without an instruction that collects the top bits of all lanes, such as NEON: **C** (`highway-081`). Gain over A 1.74-6.7x, B 0.97-2.1x, D 0.94-2.0x, E 0.99-2.2x, F 0.88-1.67x, G 0.99-1.43x. Slower than F in "all hits: all lanes" (compiled with AVX-512).
- use: count the hits: **G** (`hashbrown-044`). Gain over A 3.3-19x, B 1.78-5.3x, C 1.42-3.4x, D 1.31-2.7x, E 2.1-7.4x, F 1.27-1.49x, H 1.39-2.9x.
- Anything else: **C** (`highway-081`), the best over all measured cases without special needs. Gain over A 1.04-6.7x.

## Notes

- See the path `first-place-of-a-byte-without-a-mask-instruction` if only the first hit of a search through a long text is wanted.
- In C and G a hit is four or eight bits long: divide a position or a count by that, and clear all but one bit of each group before a walk.
