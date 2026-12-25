# Candidate with the best quotient

Problem: Find the candidate with the largest quotient of two numbers; the first one wins among equals.

Search words: cross-multiply, argmax, ratio, fraction

## Versions

- **A**: a division for each candidate, compared with the best quotient so far
- **B**: all quotients go to an array first; then the largest is searched
- **C** `opus-049` + `ffmpeg-117`: whole numbers: num * best_den is compared with best_num * den
- **D** `opus-049`: floats: the same comparison of products, one candidate after the other
- **E**: floats: divisions in 8 lanes, each lane with its own best
- **F** `opus-049`: floats: products in 8 lanes, each lane with its own best pair

## Go straight to

- size: 8 candidates; shape: whole numbers: **A**. Gain over B 1.03-2.6x, C 0.61-1.94x. Slower than C in "whole numbers, 8 candidates, each better than the one before" (compiled for plain x86-64).
- size: 64 candidates or more; shape: whole numbers: **C** (`opus-049` + `ffmpeg-117`). Gain over A 1.92-2.3x, B 1.58-3.1x.
- size: 8 candidates; shape: floats: **A**. Gain over B 1.30-3.8x, D 1.10-4.1x, E 1.08-4.2x, F 0.96-3.5x.
- size: 64 candidates or more; shape: floats: **E**. Gain over A 1.45-3.9x, B 1.02-4.3x, D 3.3-20x, F 0.88-1.30x. Slower than F in "floats, 64 candidates, each better than the one before" (compiled with AVX-512).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `quotient-compared-with-listed-values` if quotients modulo a prime are tested for equality.
- All divisors must be above zero. The products of whole numbers must fit the type: widen first.
- The ranking by lanes needs a last step that finds the first of equal winners.
- If a quotient can be below zero, begin with the first candidate as the best one; a search that begins with -1 misses it.
- Not exactly the same result: within rounding: if the products are not exact, two quotients that are nearly equal may be ranked otherwise.
