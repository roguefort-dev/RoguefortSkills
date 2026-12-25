# Short codes turned around

Problem: Turn codes of 1 to 15 bits around, so that the last bit comes first, for a list of codes with their lengths.

Search words: bit reversal, huffman, canonical, deflate

## Versions

- **A**: a loop moves one bit in each step
- **B** `highway-024`: a table of 16 entries turns four bits at a time, one code after the other
- **C** `liquiddsp-026`: a table of 256 entries turns eight bits at a time
- **D** `volk-001`: neighbouring bits are swapped, then pairs, then groups of four, then bytes, one code after the other
- **E** `volk-001`: the same swaps in a simple loop over the arrays that the compiler can turn into wide registers
- **F** `highway-024`: the table of 16 entries stands in a register, and a shuffle looks up 32 half bytes at once. Needs AVX2.

## Go straight to

- size: any: **F** (`highway-024`). Gain over A 11-122x, B 2.4-22x, C 1.53-11x, D 2.2-21x, E 0.81-8.9x. Slower than E in "1 to 15 bits, 65536 x 128: ns per code" (compiled with AVX-512).
  - On a processor without AVX2: **E** (`volk-001`). Gain over A 9.0-14x, B 1.98-2.4x, C 1.27-1.28x, D 1.89-2.3x.

## Notes

- See the path `codes-in-counting-order-turned-around` if the codes are being made from a list of lengths.
- See the path `table-of-a-prefix-code-made-for-each-block` if the look-up table of a decoder is made from the lengths.
- See the path `codes-for-symbols-by-their-lengths` if the codes must first be made from their lengths.
- The turned code must be shifted right by 16 minus its length; a length of 0 needs a case of its own if it can occur.
- E gets much of its speed from the instructions that the compiler may use. In a build for every x86-64 processor it is far behind F.
