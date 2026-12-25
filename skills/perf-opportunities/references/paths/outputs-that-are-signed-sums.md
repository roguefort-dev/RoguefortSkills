# Outputs that are signed sums

Problem: Each of n outputs is a sum of the same n inputs, each with a plus or a minus sign.

Search words: hadamard, butterfly, transform

## Versions

- **A**: each sum by itself, plus and minus written out
- **B**: the signs stand in a table; each input is multiplied by 1 or -1
- **C** `cmsisdsp-021`: one input at a time is multiplied by its column of signs and added to all outputs side by side
- **D** `faust-003`: sums and differences of pairs that several outputs need are worked out once, round after round

## Go straight to

- size: 4 outputs: **A**. Gain over B 1.44-1.52x, C 1.39-1.47x, D 0.98-1.08x.
- size: 8 outputs: **D** (`faust-003`). Gain over A 1.21-13x, B 1.60-2.4x, C 1.58-2.2x.
- size: 16 outputs:
  - Compiled for plain x86-64: **D** (`faust-003`). Gain over A 37x, B 8.7x, C 2.5x.
  - Compiled with AVX-512 allowed: **B**. Gain over A 2.1x, C 1.18x, D 2.3x.
- size: 32 outputs: **D** (`faust-003`). Gain over A 17-49x, B 1.30-11x, C 1.22-3.3x.
- Anything else: **D** (`faust-003`), the best over all measured cases without special needs. Gain over A 0.92-49x.

## Notes

- See the path `pairs-shared-by-rows-of-signs` if a program has to find the shared pairs.
- Measured with the signs of a Hadamard matrix, where the shared pairs are regular. With random signs or many zeros far fewer pairs are shared.
- Not exactly the same result: within rounding: D adds fewer times and has the smallest error.
