# Polynomial with twice the digits

Problem: Evaluate a polynomial with 6 to 20 coefficients and give the result as a pair of 64-bit floats, with more digits than one float has.

Search words: double-double, horner, fma, compensated, precision

## Versions

- **A**: every step is a multiplication and an addition of pairs
- **B**: the same in 4 lanes. Needs AVX2.
- **C** `sleef-023`: all steps in plain floats but the last three, which are done in pairs. Not if all digits of the pair must be right, or the terms do not shrink clearly from each power of x to the next.
- **D** `sleef-023`: the same in 4 lanes. Needs AVX2. Not if all digits of the pair must be right, or the terms do not shrink clearly from each power of x to the next.
- **E** `sleef-023`: only the last two steps in pairs. Not if all digits of the pair must be right, or the terms do not shrink clearly from each power of x to the next.
- **F** `sleef-023`: the same in 4 lanes. Needs AVX2. Not if all digits of the pair must be right, or the terms do not shrink clearly from each power of x to the next.
- **G** `sleef-023` + `highway-039`: the last two steps in pairs, the plain part as a tree. Not if all digits of the pair must be right, or the terms do not shrink clearly from each power of x to the next.
- **H** `sleef-023` + `highway-039`: the same in 4 lanes. Needs AVX2. Not if all digits of the pair must be right, or the terms do not shrink clearly from each power of x to the next.
- **I** `sleef-023`: only the last step in pairs. Not if the error must stay far below the last digit of a 64-bit float. Not if all digits of the pair must be right, or the terms do not shrink clearly from each power of x to the next.
- **J** `sleef-023`: the same in 4 lanes. Needs AVX2. Not if the error must stay far below the last digit of a 64-bit float. Not if all digits of the pair must be right, or the terms do not shrink clearly from each power of x to the next.

## Go straight to

- use: a list of numbers; size: 6 to 12 coefficients:
  - Compiled for plain x86-64: **J** (`sleef-023`). Gain over A 52-79x, B 15-26x, C 11-15x, D 2.3-2.9x, E 8.1-9.6x, F 1.61-1.90x, G 5.5-8.7x, H 1.18-1.79x, I 5.0-5.1x.
    - On a processor without AVX2: **I** (`sleef-023`). Gain over A 10-16x, C 2.2-3.1x, E 1.62-1.92x, G 1.10-1.74x.
      - If the error must stay far below the last digit of a 64-bit float: **G** (`sleef-023` + `highway-039`). Gain over A 6.0-14x, C 1.77-2.0x, E 1.10-1.48x.
        - If all digits of the pair must be right, or the terms do not shrink clearly from each power of x to the next: **A**.
  - Compiled with AVX-512 allowed: **I** (`sleef-023`). Gain over A 14-23x, B 25-43x, C 1.42-3.8x, D 2.5-4.8x, E 1.06-2.1x, F 1.79-3.2x, G 1.02-2.1x, H 1.33-3.1x, J 1.12-1.67x.
    - If the error must stay far below the last digit of a 64-bit float: **E** (`sleef-023`). Gain over A 6.5-15x, B 12-28x, C 1.34-1.79x, D 2.3-2.5x, F 1.49-1.78x, G 0.88-0.97x, H 1.25-1.43x. Slower than G in "list of 2048, 12 coefficients, x up to 0.5: ns per value" (compiled with AVX-512).
      - If all digits of the pair must be right, or the terms do not shrink clearly from each power of x to the next: **A**. Gain over B 1.83-1.90x.
- use: a list of numbers; size: about 20 coefficients:
  - Compiled for plain x86-64: **H** (`sleef-023` + `highway-039`). Gain over A 96x, B 34x, C 11x, D 2.3x, E 8.3x, F 1.73x, G 4.4x, I 6.0x, J 1.20x.
    - On a processor without AVX2: **G** (`sleef-023` + `highway-039`). Gain over A 22x, C 2.6x, E 1.90x, I 1.36x.
      - If all digits of the pair must be right, or the terms do not shrink clearly from each power of x to the next: **A**.
  - Compiled with AVX-512 allowed: **G** (`sleef-023` + `highway-039`). Gain over A 25x, B 49x, C 1.76x, D 3.3x, E 1.45x, F 2.5x, H 1.39x, I 1.01x, J 1.70x.
    - If all digits of the pair must be right, or the terms do not shrink clearly from each power of x to the next: **A**. Gain over B 1.94x.
- use: each number depends on the result before: **G** (`sleef-023` + `highway-039`). Gain over A 3.3-12x, C 1.34-2.0x, E 1.07-1.77x, I 0.73-1.50x. Slower than I in "each waits for the one before, 6 coefficients, x up to 0.0625: ns per value" (compiled for plain x86-64).
  - If all digits of the pair must be right, or the terms do not shrink clearly from each power of x to the next: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `polynomial-of-many-terms` if the digits of one float are enough.
- See the path `square-root-as-a-pair` if a square root is wanted.
- See the path `dot-product-with-twice-the-digits` if products of two lists are added up.
- If the digits of one 64-bit float are enough, do all steps in plain floats: that is another result, and faster in most cases.
- Work out the error for your own coefficients and the largest x, then take the version with the fewest steps in pairs that is still good enough.
- The compiler must not reorder float operations in this code ("fast math"), or the pairs lose their lower part.
- The versions in 4 lanes also use fused multiply-add.
- The plain loop over a list runs in lanes only if the compiler unrolls the loop over the coefficients. With many coefficients, cut that loop into parts of a few steps.
- Not exactly the same result: within the error of the pair, which grows from version to version as fewer steps are done in pairs, and with the size of x.
