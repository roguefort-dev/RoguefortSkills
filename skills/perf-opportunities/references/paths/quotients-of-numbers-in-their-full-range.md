# Quotients of numbers in their full range

Problem: Divide many 32-bit whole numbers without a sign by the same number, known only at run time; both may have any value.

Search words: magic number, multiply-high, invariant division, reciprocal

## Versions

- **A**: a division for each number
- **B** `mimalloc-028`: the high half of number times factor, then an addition and two shifts; factor and shifts are made once
- **C** `mimalloc-028`: times 2^64 / d, rounded up, in 128 bits; the upper half is the quotient
- **D** `liquiddsp-036`: turned into a 64-bit float, times a value just above 1 / d, cut to a whole number
- **E** `highway-048`: turned into a 64-bit float, divided by d, cut to a whole number

## Go straight to

- use: the quotients do not depend on each other: **B** (`mimalloc-028`). Gain over A 7.9-20x, C 2.4-5.3x, D 1.36-2.6x, E 3.7-3.8x.
- use: each number is made from the quotient before it: **C** (`mimalloc-028`). Gain over A 1.86-2.0x, B 1.67x, D 2.8x, E 4.5-4.6x.
- Anything else: **B** (`mimalloc-028`), the best over all measured cases without special needs. Gain over A 1.12-20x.

## Notes

- See the path `quotients-of-64-bit-numbers` if the numbers have 64 bits.
- See the path `divide-by-one-run-time-number` if the numbers are small sums and the result is rounded to the nearest.
- See the path `quotients-rounded-down` if the numbers have a sign.
- See the path `weights-from-average-differences` if the quotients are only used to look up a weight.
- A divisor of zero needs a test before. The factor of C does not fit into 64 bits for divisor 1.
- The factor of D must be the next float above 1 / d, or multiples of d come out one too small.
- Side by side a compiler can make vectors of B, D and E, but not of C. For a single division in the middle of other work the second case is the better guide.
