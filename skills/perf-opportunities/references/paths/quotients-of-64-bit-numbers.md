# Quotients of 64 bit numbers

Problem: Divide many 64-bit whole numbers without a sign by the same number, known only at run time.

Search words: magic number, multiply-high, 128-bit, reciprocal

## Versions

- **A**: a division for each number
- **B**: a test whether both numbers fit into 32 bits; if so, a 32-bit division
- **C** `mimalloc-028`: the high half of number times factor in 128 bits, then an addition and two shifts; factor and shifts are made once

## Go straight to

- size: any: **C** (`mimalloc-028`). Gain over A 1.22-3.5x, B 1.27-3.8x.

## Notes

- See the path `quotients-of-numbers-in-their-full-range` if the numbers have 32 bits.
- A divisor of zero needs a test before.
- Making the factor needs one 128-bit division, which is not in the times: C is for a divisor that stays for many numbers.
- B gained nothing here, on a Ryzen 9 7900X. Processors on which a 64-bit division takes much longer than a 32-bit one were not measured.
