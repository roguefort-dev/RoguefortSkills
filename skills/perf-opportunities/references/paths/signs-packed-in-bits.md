# Signs packed in bits

Problem: Give whole numbers their signs from packed bits, eight numbers for each byte; the last sign follows from the parity of the others.

Search words: negate, conditional, branchless, codebook

## Versions

- **A**: each number is tested and negated
- **B**: the parity bit is made once, then a jump for each number
- **C** `opus-069`: a mask from each bit, exclusive or and subtraction, one number at a time without vectors
- **D** `opus-069`: the same formula in a loop, with the last number apart
- **E**: multiply by 1 or -1
- **F** `opus-069` + `highway-032`: the mask comes from two shifts
- **G** `opus-069`: the parity bit is made once, then the formula in a loop for all eight
- **H**: a table with eight masks for each value of the byte. Takes more memory.
- **I**: vectors by hand: the byte is spread into lanes, then multiply by 1 or -1. Needs AVX2.
- **J** `opus-069`: vectors by hand: the byte is spread into lanes as masks, then exclusive or and subtraction. Needs AVX2.

## Go straight to

- size: any: **I**. Gain over A 1.38-3.1x, B 4.8-21x, C 4.7-6.0x, D 1.62-2.6x, E 1.54-3.2x, F 1.61-2.7x, G 1.49-2.6x, H 0.98-5.2x, J 0.99-1.02x.
  - On a processor without AVX2: **H**. Gain over A 2.5-3.1x, B 4.9-17x, C 5.0-5.3x, D 2.2-2.7x, E 3.0-3.3x, F 2.2-2.8x, G 2.2-2.6x.
    - If memory is tight: **G** (`opus-069`). Gain over A 1.13-1.19x, B 1.86-6.5x, C 2.0-2.3x, D 1.01-1.04x, E 1.25-1.36x, F 1.02-1.08x.

## Notes

- See the path `signs-of-floats-packed-in-bits` if the numbers are floats.
- The compiler turns A into the mask formula and vectors itself when it may use all instructions.
