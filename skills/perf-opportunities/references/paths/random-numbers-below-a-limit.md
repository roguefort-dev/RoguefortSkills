# Random numbers below a limit

Problem: Fill an array with random whole numbers below a limit of at most 16 bits, each with the same chance.

Search words: generator, multiply-shift, rejection sampling, rng, bias

## Versions

- **A**: one call for each number; 64 bits times the limit, the upper half is the number; seldom a new draw
- **B** `fnl-012`: the same with 32 bits, so a call serves two numbers
- **C** `fnl-012`: the same with 16 bits, so a call serves four numbers

## Go straight to

- size: any: **B** (`fnl-012`). Gain over A 0.97-1.24x, C 0.88-8.1x. Slower than C in "1000000 numbers below 6" (compiled with AVX-512).

## Notes

- See the path `random-flags-one-by-one` if the limit is two.
- See the path `random-number-below-a-bound` if the bound changes from number to number, or is above 16 bits.
- The gain of B is small because the generator is fast; it grows with the cost of a call. For 10 numbers there was none.
- The new draw keeps the chances equal. With 16 bits and a limit of 40,000 it is needed for a large part of the numbers, and the branch for it is hard to foresee.
- With a small limit C was ahead of B only for a list of a million numbers, and not in every run; for 1,000 numbers it was behind.
- Not exactly the same result: within chance: the chances are the same, but the list differs from that of A for the same start of the generator.
