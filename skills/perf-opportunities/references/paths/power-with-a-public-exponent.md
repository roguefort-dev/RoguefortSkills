# Power with a public exponent

Problem: A power modulo a large prime with an exponent that is no secret.

## Versions

- **A**: starts from one, a square for each bit and a product for each set bit
- **B** `boringssl-002`: starts from the base instead of from one
- **C**: windows of 4 bits, starting from one
- **D** `boringssl-002`: windows of 4 bits, starting from the first window
- **E** `cpython-015`: sliding windows of 5 bits
- **F**: fixed windows of 5 bits
- **G** `boringssl-010`: a planned chain for one constant exponent

## Go straight to

- a constant exponent with long runs of equal bits: **G** (`boringssl-010`). Faster than A 2.1x, B 2.1-2.2x, C 1.3-1.43x, D 1.26-1.4x, E 1.26-1.32x, F 1.4-1.41x.
- small exponents with few set bits: **B** (`boringssl-002`). Faster than A 1.09-1.65x, C 2.4-8.0x, D 2.1-6.4x, E 2.1-7.0x, F 3.1-13x.
- any exponent of 64 bits or more: **E** (`cpython-015`). Faster than A 1.05-1.23x, B 1.06-1.25x, C 1.07-1.11x, D 0.99-1.07x, F 1.1-1.25x.

## Notes

- For inverses see the path `inverses-modulo-a-prime`, for roots of quotients `root-of-a-quotient-modulo-a-prime`.
