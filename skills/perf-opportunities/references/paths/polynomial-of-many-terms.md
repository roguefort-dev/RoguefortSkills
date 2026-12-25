# Polynomial of many terms

Problem: Evaluate a polynomial with 6 or 12 coefficients in 64-bit floats.

Search words: horner, estrin, fma, dependency chain

## Versions

- **A**: each power of x is multiplied up from the start again
- **B**: the next power is the last one times x
- **C** `volk-011`: one chain: r = r * x + c, from the highest coefficient down
- **D**: the lower and the upper half are two chains, joined with a power of x
- **E** `highway-061`: two chains in x squared, one for the even and one for the odd terms
- **F** `highway-039`: a tree: pairs c + d * x, joined with x squared, x to the 4th and x to the 8th
- **G** `highway-039`: the pairs c + d * x, then one chain over them in x squared

## Go straight to

- use: a list of numbers that do not depend on each other: **G** (`highway-039`). Gain over A 1.93-5.4x, B 1.27-1.90x, C 0.93-1.82x, D 1.08-1.21x, E 1.00-1.21x, F 0.97-1.15x.
- use: each number needs the result of the one before: **F** (`highway-039`). Gain over A 1.19-2.8x, B 1.27-2.0x, C 1.37-2.3x, D 1.00-1.35x, E 1.10-1.51x, G 1.00-1.35x.
- Anything else: **F** (`highway-039`), the best over all measured cases without special needs. Gain over A 1.19-5.0x.

## Notes

- See the path `polynomial-with-twice-the-digits` if the result needs more digits than one float has.
- For an infinite x only the single chain is sure to give an infinity; versions that join parts can give NaN. A high power can overflow although the result would not.
- Close to a zero of the polynomial the rounding can be as large as the result, in every version.
- Not exactly the same result: within rounding.
