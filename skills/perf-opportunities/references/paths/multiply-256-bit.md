# Multiply 256 bit

Problem: Multiply whole numbers of 256 bits and keep the low 256 bits.

Search words: uint256, bignum, limb, truncated, mulx

## Versions

- **A**: a loop over eight limbs of 32 bits
- **B**: a loop over four limbs of 64 bits with products of 128 bits
- **C** `clickhouse-051`: two halves of 128 bits; the products above the result are left out
- **D** `clickhouse-051`: a test whether both numbers fit in 64 bits, then one product; else the halves. Its time depends on the input: not for secrets.
- **E** `clickhouse-051` + `polars-056`: the test once for each block of 1,024 pairs; else the halves. Its time depends on the input: not for secrets.

## Go straight to

- shape: all values fit in 64 bits, or only a few in a few places are wider: **D** (`clickhouse-051`). Gain over A 1.74-9.9x, B 1.47-2.2x, C 1.73-2.7x, E 0.89-1.50x. Slower than E in "n=1000, 64-bit values" (compiled with AVX-512).
  - If the input is secret: **B**. Gain over A 1.19-4.6x, C 1.17-1.26x.
- shape: many or all values are wider: **B**. Gain over A 1.19-4.6x, C 1.18-1.28x, D 1.16-1.63x, E 1.36-1.80x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.19-4.6x.

## Notes

- The tests are for numbers without a sign; negative numbers in two's complement look wide and always take the slow way.
- The two halves and the four limbs of 64 bits do the same ten products. Which of them is faster, by up to a quarter, depends on the loop around them and the compiler: try both.
