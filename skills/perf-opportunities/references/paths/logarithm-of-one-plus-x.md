# Logarithm of one plus x

Problem: Work out ln(1 + x) for 64-bit floats, also for x close to zero.

Search words: log1p, precision, cancellation

## Versions

- **A**: the function of the library for exactly this, for each number
- **B**: the usual logarithm of the library, of the rounded sum 1 + x. Not if x can be close to zero.
- **C**: own steps; the sum and the quotient after it are kept as pairs of floats. Not if x can be -1 or less, infinite, NaN or close to the largest float.
- **D**: the same in 4 lanes. Needs AVX2. Not if x can be -1 or less, infinite, NaN or close to the largest float.
- **E**: own steps with the rounded sum; what the rounding took away is divided by the sum and added. Not if x can be -1 or less, infinite, NaN or close to the largest float.
- **F**: the same in 4 lanes. Needs AVX2. Not if x can be -1 or less, infinite, NaN or close to the largest float.
- **G**: own steps: the logarithm of the rounded sum u, times x / (u - 1). Not if x can be -1 or less, infinite, NaN or close to the largest float.
- **H**: the same in 4 lanes. Needs AVX2. Not if x can be -1 or less, infinite, NaN or close to the largest float.
- **I** `sleef-018`: own steps without the sum, but the scaled number lies between 1 and 2, so that digits cancel just below 1. Not if x can be close to zero. Not if x can be -1 or less, infinite, NaN or close to the largest float.
- **J** `sleef-018` + `highway-053`: own steps; the scaled x is worked out without ever adding x to 1, and the scaled number lies around 1. Not if x can be -1 or less, infinite, NaN or close to the largest float.
- **K** `sleef-018` + `highway-053`: the same in 4 lanes. Needs AVX2. Not if x can be -1 or less, infinite, NaN or close to the largest float.
- **L** `sleef-018` + `highway-053` + `highway-039`: the same, with the polynomial as a tree. Not if x can be -1 or less, infinite, NaN or close to the largest float.
- **M** `sleef-018` + `highway-053` + `highway-039`: the same tree in 4 lanes. Needs AVX2. Not if x can be -1 or less, infinite, NaN or close to the largest float.

## Go straight to

- use: a list of numbers:
  - Compiled for plain x86-64: **F**. Gain over A 4.1-9.9x, B 2.7-8.1x, C 6.3-7.5x, D 2.2-2.7x, E 2.5-2.6x, G 3.0-3.7x, H 1.08-1.30x, I 3.8-4.6x, J 2.5-3.0x, K 0.90-1.13x, L 2.2-2.7x, M 0.91-1.10x. Slower than K in "list of 2 million, x from 1e-12 to 0.001 in size: ns per number" (compiled for plain x86-64).
    - On a processor without AVX2: **E**. Gain over A 1.62-4.0x, B 1.08-3.2x, C 2.5-3.0x, G 1.18-1.46x, I 1.48-1.83x, J 0.97-1.20x, L 0.88-1.09x. Slower than L in "list of 2 million, x from 1e-12 to 0.001 in size: ns per number" (compiled for plain x86-64).
      - If x can be -1 or less, infinite, NaN or close to the largest float: **B**. Gain over A 1.22-1.51x.
        - If x can be close to zero: **A**.
  - Compiled with AVX-512 allowed: **E**. Gain over A 5.7-14x, B 4.3-11x, C 2.1-2.7x, D 3.0-3.7x, F 1.37-1.42x, G 1.04-1.08x, H 1.48-1.61x, I 1.06-1.43x, J 0.84-1.14x, K 1.25-1.60x, L 0.90-1.19x, M 1.27-1.60x. Slower than J in "list of 2048, x from 1e-12 to 0.001 in size: ns per number" (compiled with AVX-512).
    - If x can be -1 or less, infinite, NaN or close to the largest float: **B**. Gain over A 1.23-1.36x.
      - If x can be close to zero: **A**.
- use: each number depends on the result before: **B**. Gain over A 1.08-1.21x, C 2.0-3.1x, E 1.21-2.2x, G 1.23-1.92x, I 1.41-2.5x, J 1.17-1.85x, L 1.02-1.44x.
  - If x can be close to zero: **A**. Gain over C 1.68-2.9x, E 1.08-2.0x, G 1.10-1.77x, J 1.05-1.70x, L 0.91-1.32x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The versions in 4 lanes also use fused multiply-add.
- If a few numbers of a list are outside the range, work out all of them with the own steps and send those few to the library afterwards.
- Not exactly the same result: within a few units in the last place and the sign of a zero; B and I lose all digits for x close to zero.
