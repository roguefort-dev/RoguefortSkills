# Power with a public exponent

Problem: A power modulo a large prime with an exponent that is no secret.

Search words: modular exponentiation, verify, window, square and multiply

## Versions

- **A**: starts from one, a square for each bit and a product for each set bit
- **B** `boringssl-002`: starts from the base instead of from one
- **C**: windows of 4 bits, starting from one
- **D** `boringssl-002`: windows of 4 bits, starting from the first window
- **E** `cpython-015`: sliding windows of 5 bits
- **F**: fixed windows of 5 bits
- **G** `boringssl-010`: a planned chain for one constant exponent. Not if the exponent is not fixed when the program is built.

## Go straight to

- size: about 250 bits; shape: long runs of equal bits in the exponent: **G** (`boringssl-010`). Gain over A 2.1x, B 2.1-2.2x, C 1.30-1.43x, D 1.26-1.39x, E 1.26-1.32x, F 1.40-1.41x.
  - If the exponent is not fixed when the program is built: **E** (`cpython-015`). Gain over A 1.60-1.66x, B 1.64-1.69x, C 1.03-1.08x, D 1.00-1.05x, F 1.06-1.12x.
- size: small exponents with few set bits: **B** (`boringssl-002`). Gain over A 1.09-1.66x, C 2.5-8.0x, D 2.2-6.4x, E 2.2-7.1x, F 3.1-13x.
- size: any exponent of 64 bits or more; shape: bits at random: **E** (`cpython-015`). Gain over A 1.05-1.23x, B 1.06-1.25x, C 1.06-1.10x, D 1.01-1.07x, F 1.10-1.26x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `inverses-modulo-a-prime` if the power is an inverse.
- See the path `root-of-a-quotient-modulo-a-prime` if the power is a root of a quotient.
- See the path `whole-power-with-a-varying-exponent` if the numbers fit in one machine word.
- See the path `power-modulo-a-long-number` if the modulus is not known beforehand.
- None of these is for a secret exponent: the steps or the places read in a table depend on it.
